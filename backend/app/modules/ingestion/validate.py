"""Check a read workbook against its template; turn good rows into MES records.

Pure and deterministic (no I/O, `now` passed in), so the report can be rebuilt at load time
from the stored file and unit-tested on Tanvi's fixtures. Messages say what is wrong and what
to do, in the plant's own row numbers.

Counting (matches the Validate screen): every data row is checked; a row is "ready" when it has
no error and no warning. Load needs zero errors; rows with warnings load, except exact
duplicates, which are skipped.
"""

import calendar
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from app.core.times import clock_change
from app.modules.ingestion.formats import (
    DT_RE,
    MONTH_RE,
    Formats,
    find,
    read_number,
    template_columns,
)
from app.modules.ingestion.issues import Issue, Level
from app.modules.ingestion.reader import Sheet
from app.modules.ingestion.template import Rules, SheetSpec, Template, detect, norm
from app.modules.mesdata.service import TABLES

Record = dict[str, Any]

EXCEL_EPOCH = datetime(1899, 12, 30)
MONTH_ABBR = calendar.month_abbr
MONTH_NAME = calendar.month_name
PASSED = ("OK", "PASS", "PASSED", "GOOD")
MAX_CODE = 40
FORCE_MISSING = "Press force missing. Fill in the force or delete the row."


@dataclass
class Report:
    template: str
    sheets: list[dict[str, Any]]
    issues: list[Issue]
    by_sheet: dict[str, dict[str, int]]
    records: dict[str, list[Record]] = field(default_factory=lambda: {t: [] for t in TABLES})
    # What the file doesn't say about its dates and numbers (formats.py). While `pending`, the
    # unclear values are left unread, so the records must not be loaded.
    questions: list[dict[str, Any]] = field(default_factory=list)
    pending: bool = False
    # Files read through matched columns only (matched.py).
    preview: list[dict[str, Any]] = field(default_factory=list)
    parts: int = 0
    lots: dict[str, int] = field(default_factory=dict)  # lot -> pieces
    changes: int = 0  # tool changes
    unmatched: bool = False  # nobody has said what the columns hold, so no row was checked

    @property
    def status(self) -> str:
        if self.unmatched:
            return "needs_match"
        return "needs_answer" if self.pending else "has_errors" if self.errors else "ready"

    @property
    def errors(self) -> int:
        return sum(1 for i in self.issues if i.level == "error")

    @property
    def warnings(self) -> int:
        return sum(1 for i in self.issues if i.level == "warning")

    def summary(self) -> dict[str, Any]:
        rows = sum(s["rows"] for s in self.by_sheet.values())
        not_ready = sum(s["not_ready"] for s in self.by_sheet.values())
        return {
            "rows_checked": rows,
            "ready": rows - not_ready,
            "warnings": self.warnings,
            "errors": self.errors,
            "by_sheet": {
                n: {k: v for k, v in s.items() if k != "not_ready"}
                for n, s in self.by_sheet.items()
            },
        }


class UnknownLayout(Exception):
    """Not the built-in template: the file's columns have to be matched (layouts.py)."""


def check(
    sheets: list[Sheet],
    notes: list[Issue],
    *,
    now: datetime,
    time_zone: str,
    rules: Rules | None = None,
    read_as: dict[str, str] | None = None,
) -> Report:
    """`time_zone`: the plant's, for times the file writes without one. `rules`: what
    the plant's own serials and codes mean. `read_as`: the person's answers to the report's
    questions ({"date_order": "dmy"})."""
    tpl = detect([(s.name, s.headers) for s in sheets])
    if tpl is None:
        raise UnknownLayout
    fmt = find(sheets, template_columns(tpl), read_as or {})
    notes = notes + [Issue("info", code, message) for code, message in fmt.notes]
    report = Report(tpl.name, [], notes, {}, questions=fmt.questions, pending=fmt.pending)
    parts: dict[str, str] = {}  # serial -> part number, from Serials
    order = {spec.name: i for i, spec in enumerate(tpl.sheets)}

    def position(s: Sheet) -> int:  # Serials first: it gives each serial its part
        spec = tpl.sheet(s.name)
        return order[spec.name] if spec else len(order)

    for sheet in sorted(sheets, key=position):
        spec = tpl.sheet(sheet.name)
        if spec is None:
            report.issues.append(
                Issue(
                    "info",
                    "sheet_ignored",
                    f"Not part of template {tpl.name}; ignored.",
                    sheet=sheet.name,
                )
            )
            continue
        SheetCheck(
            tpl, spec, sheet, report, parts, now, fmt, ZoneInfo(time_zone), rules or Rules()
        ).run()
    return report


def serial_problem(serial: str, example: str | None) -> tuple[str, str] | None:
    """(issue code, message) when a serial isn't written like the plant's example: the letters
    stay, the digits can vary. Without an example any serial is fine."""
    if not example:
        return None
    digit = [c.isdigit() for c in example]
    if len(serial) == len(example) and all(
        s.isdigit() or s == "O" if d else s == e
        for s, e, d in zip(serial, example, digit, strict=True)
    ):
        if any(s == "O" and d for s, d in zip(serial, digit, strict=True)):
            return "serial_letter_o", "Letter O in a number; check the label."
        return None
    if re.fullmatch(re.sub(r"\d+", r"\\d+", re.escape(example)), serial):
        return (
            "serial_length",
            f"Serial has {len(serial)} characters, expected {len(example)}. "
            "Check the last digit against the part label.",
        )
    return "serial_pattern", f"Doesn't look like {example}, the example in Plant settings."


def _month(name: str) -> int | None:
    """English month names, short or full."""
    n = name.title()
    return next((i for i in range(1, 13) if n in (MONTH_ABBR[i], MONTH_NAME[i])), None)


class SheetCheck:
    def __init__(
        self,
        tpl: Template,
        spec: SheetSpec,
        sheet: Sheet,
        report: Report,
        parts: dict[str, str],
        now: datetime,
        fmt: Formats,
        tz: ZoneInfo,
        rules: Rules,
    ) -> None:
        self.tpl, self.spec, self.sheet, self.report, self.parts = tpl, spec, sheet, report, parts
        self.tz = tz
        self.rules = rules
        self.new_codes: set[str] = set()
        self.now = now
        self.fmt = fmt
        self.bad_rows: set[int] = set()
        self.idx: dict[str, int] = {}
        self.factor: dict[str, float] = {}
        self.row = 0
        self.forces: dict[tuple[str, str], tuple[float, int]] = {}

    # ---- reporting ---------------------------------------------------------------------------
    def issue(
        self, level: Level, code: str, message: str, column: str | None = None, value: Any = None
    ) -> None:
        self.report.issues.append(
            Issue(
                level,
                code,
                message,
                sheet=self.sheet.name,
                row=self.row or None,
                column=column,
                value=value,
            )
        )
        if self.row and level in ("error", "warning"):
            self.bad_rows.add(self.row)

    def errors_in_row(self, before: int) -> bool:
        return any(i.level == "error" for i in self.report.issues[before:])

    # ---- columns -----------------------------------------------------------------------------
    def map_columns(self) -> bool:
        keys = {norm(h): i for i, h in enumerate(self.sheet.headers) if h}
        ok = True
        for col in self.spec.cols:
            i = keys.get(norm(col.name))
            if i is not None:
                header = self.sheet.headers[i]
                if header != col.name:
                    self.report.issues.append(
                        Issue(
                            "info",
                            "header_alias",
                            f"{header} maps to {col.name}.",
                            sheet=self.sheet.name,
                            row=self.sheet.header_row,
                            column=header,
                        )
                    )
                self.idx[col.name] = i
                continue
            alt = next(((h, u, f) for h, (u, f) in col.alt_units.items() if norm(h) in keys), None)
            if alt:
                header, unit, factor = alt
                self.idx[col.name], self.factor[col.name] = keys[norm(header)], factor
                self.report.issues.append(
                    Issue(
                        "warning",
                        "unit_converted",
                        f"Converted {unit} to kN (x{factor:g}).",
                        sheet=self.sheet.name,
                        column=header,
                    )
                )
            elif col.required:
                ok = False
                self.report.issues.append(
                    Issue(
                        "error",
                        "missing_column",
                        f"Column {col.name} ({col.label}) not found.",
                        sheet=self.sheet.name,
                        row=self.sheet.header_row,
                        column=col.name,
                    )
                )
        return ok

    # ---- cell readers ------------------------------------------------------------------------
    def raw(self, values: list[Any], name: str) -> Any:
        i = self.idx.get(name)
        return None if i is None or i >= len(values) else values[i]

    def text(self, values: list[Any], name: str, *, required: bool = False) -> str | None:
        v = self.raw(values, name)
        if isinstance(v, float) and v.is_integer():
            v = int(v)
        s = None if v is None else str(v).strip() or None
        if s is None and required:
            self.missing(name)
        return s

    def missing(self, name: str) -> None:
        msg = FORCE_MISSING if name == "Force_kN" else f"{self.spec.col(name).label} missing."
        self.issue("error", "missing_value", msg, column=name)

    def number(self, values: list[Any], name: str, *, required: bool = False) -> float | None:
        v = self.raw(values, name)
        if v is None or (isinstance(v, str) and not v.strip()):
            if required:
                self.missing(name)
            return None
        n: float | None
        if isinstance(v, str):
            read = read_number(v)
            n = read.value if read else None
            if read and read.by_mark:
                if self.fmt.decimal is None:
                    return None  # asked on the import (Report.questions)
                if self.fmt.decimal == "mixed":
                    self.issue(
                        "error",
                        "number_ambiguous",
                        "This number can be read two ways. The file uses both a comma and a point "
                        "as the decimal mark; write it without a thousands separator.",
                        column=name,
                        value=v,
                    )
                    return None
                n = read.by_mark[self.fmt.decimal]
        else:
            n = float(v) if isinstance(v, int | float) else None
        if n is None:
            self.issue(
                "error",
                "not_a_number",
                f"{self.spec.col(name).label}: '{v}' is not a number.",
                column=name,
                value=v,
            )
            return None
        return n * self.factor.get(name, 1.0)

    def serial(self, values: list[Any], name: str = "SerialNo") -> str | None:
        s = self.text(values, name, required=True)
        if s is None:
            return None
        if s != s.upper():
            s = s.upper()
            self.issue("warning", "serial_case", "Serial upper-cased.", column=name, value=s)
        problem = serial_problem(s, self.rules.serial_example)
        if problem is None:
            return s
        self.issue("error", *problem, column=name, value=s)
        return None

    def ts(self, values: list[Any], name: str, *, required: bool = False) -> datetime | None:
        v = self.raw(values, name)
        if v is None or (isinstance(v, str) and not v.strip()):
            if required:
                self.missing(name)
            return None
        local: datetime | None
        if isinstance(v, datetime):
            local = v
        elif isinstance(v, date):
            local = datetime(v.year, v.month, v.day)
        elif isinstance(v, int | float):
            local = EXCEL_EPOCH + timedelta(days=float(v))
        else:
            local = self.parse_text_ts(str(v).strip(), name)
        if local is None:
            return None
        if not local.tzinfo and (change := clock_change(local, self.tz)):
            why = (
                "The clocks went back, so this time happened twice. Read as the first one."
                if change == "repeated"
                else "The clocks went forward, so this time never existed. Read as an hour later."
            )
            self.issue("warning", "clock_change", why, column=name, value=v)
        at = (local if local.tzinfo else local.replace(tzinfo=self.tz)).astimezone(UTC)
        if at > self.now + timedelta(days=1):
            self.issue("error", "future_date", "Date is in the future.", column=name, value=v)
            return None
        return at

    def parse_text_ts(self, s: str, name: str) -> datetime | None:
        if s[:4].isdigit():  # 2026-11-20 21:55, with or without a time zone
            try:
                return datetime.fromisoformat(s.replace("/", "-"))
            except ValueError:
                pass
        if (named := MONTH_RE.fullmatch(s)) and (month := _month(named[2])):
            s = f"{named[1]}-{month}-{named[3]}" + (f" {named[4]}" if named[4] else "")
        m = DT_RE.match(s)
        if not m:
            self.issue(
                "error",
                "not_a_date",
                "Not a date we can read. Use DD-MM-YYYY HH:MM.",
                column=name,
                value=s,
            )
            return None
        a, sep, b, year = int(m[1]), m[2], int(m[3]), int(m[4])
        hh, mm, ss = int(m[5] or 0), int(m[6] or 0), int(m[7] or 0)
        day, month = a, b
        if sep == "/":
            if b > 12 >= a:  # 11/20/2026 can only be month first
                day, month = b, a
                if self.fmt.date_order == "mixed":
                    self.issue(
                        "warning",
                        "date_order",
                        f"Read as {day} {MONTH_ABBR[month]} {year} (month first).",
                        column=name,
                        value=s,
                    )
            elif a <= 12 and b <= 12 and a != b:
                if self.fmt.date_order is None:
                    return None  # asked on the import (Report.questions)
                if self.fmt.date_order == "mixed":
                    self.issue(
                        "error",
                        "date_ambiguous",
                        "This date can be read two ways. The file has dates in both orders; "
                        "write it as YYYY-MM-DD.",
                        column=name,
                        value=s,
                    )
                    return None
                if self.fmt.date_order == "mdy":
                    day, month = b, a
        if m[8]:  # 9:55 PM
            if not 1 <= hh <= 12:
                hh = 99  # reported below as not a real time
            else:
                hh = hh % 12 + (12 if m[8].upper() == "P" else 0)
        if not 1 <= month <= 12:
            self.issue(
                "error",
                "not_a_real_date",
                f"Not a real date. There is no month {month}. Use DD-MM-YYYY.",
                column=name,
                value=s,
            )
            return None
        dim = calendar.monthrange(year, month)[1]
        if not 1 <= day <= dim:
            msg = (
                f"Not a real date. {year} is not a leap year."
                if month == 2 and day == 29
                else f"Not a real date. {MONTH_NAME[month]} has {dim} days. Use DD-MM-YYYY."
            )
            self.issue("error", "not_a_real_date", msg, column=name, value=s)
            return None
        if hh > 23 or mm > 59 or ss > 59:
            self.issue(
                "error",
                "not_a_real_time",
                f"Not a real time ({m[5]}:{m[6]}).",
                column=name,
                value=s,
            )
            return None
        return datetime(year, month, day, hh, mm, ss)

    def handler(self) -> Callable[[list[Any]], list[tuple[str, Record]]]:
        row: Callable[[list[Any]], list[tuple[str, Record]]] = getattr(
            self, f"row_{self.spec.name.lower()}"
        )
        return row

    # ---- rows --------------------------------------------------------------------------------
    def run(self) -> None:
        sheet, spec = self.sheet, self.spec
        self.report.sheets.append(
            {
                "name": sheet.name,
                "label": spec.label,
                "rows": len(sheet.rows),
                "tables": list(spec.tables),
                "header_row": sheet.header_row,
            }
        )
        columns_ok = self.map_columns()
        handler = self.handler()
        seen_rows: dict[tuple[Any, ...], int] = {}
        for excel_row, values in sheet.rows:
            self.row = excel_row
            first = next((v for v in values if v is not None and str(v).strip()), None)
            if isinstance(first, str) and first.strip().lower().startswith("total"):
                self.issue("error", "not_a_part_row", "Totals row is not a part row.")
                continue
            if not columns_ok:
                self.bad_rows.add(excel_row)
                continue
            key = tuple(values)
            if key in seen_rows:
                self.issue(
                    "warning",
                    "exact_duplicate",
                    f"Exact duplicate of row {seen_rows[key]}; will be skipped.",
                )
                continue
            seen_rows[key] = excel_row
            before = len(self.report.issues)
            records = handler(values)
            if records and not self.errors_in_row(before):
                for table, rec in records:
                    rec["source_row"] = excel_row
                    rec.setdefault("line", self.tpl.line)
                    self.report.records[table].append(rec)
        self.row = 0
        errors = sum(1 for i in self.report.issues if i.sheet == sheet.name and i.level == "error")
        warnings = sum(
            1 for i in self.report.issues if i.sheet == sheet.name and i.level == "warning"
        )
        self.report.by_sheet[sheet.name] = {
            "rows": len(sheet.rows),
            "errors": errors,
            "warnings": warnings,
            "not_ready": len(self.bad_rows),
        }

    def row_serials(self, v: list[Any]) -> list[tuple[str, Record]]:
        serial = self.serial(v)
        part = self.text(v, "PartNo", required=True)
        end = self.ts(v, "EndTS", required=True)
        status = self.text(v, "Status", required=True)
        disp_no, loc = self.text(v, "DispNo"), self.text(v, "Loc")
        disp_at = self.ts(v, "DispDate") if disp_no else None
        if serial is None or end is None:
            return []
        if part:
            self.parts[serial] = part
        out: list[tuple[str, Record]] = [
            (
                "production_events",
                {
                    "station": self.tpl.line,
                    "serial_no": serial,
                    "event_type": "completed",
                    "ts": end,
                    "part_no": part,
                    "part_rev": self.text(v, "PartRev"),
                    "work_order": self.text(v, "WO"),
                    "result": status,
                    "tool_id": None,
                    "operator_id": None,
                    "ref": None,
                    "location": loc,
                },
            )
        ]
        if disp_no and disp_at:
            out.append(
                (
                    "production_events",
                    {
                        "station": "SHIP",
                        "serial_no": serial,
                        "event_type": "dispatched",
                        "ts": disp_at,
                        "part_no": part,
                        "part_rev": None,
                        "work_order": None,
                        "result": None,
                        "tool_id": None,
                        "operator_id": None,
                        "ref": disp_no,
                        "location": loc,
                    },
                )
            )
        return out

    def row_presslog(self, v: list[Any]) -> list[tuple[str, Record]]:
        serial = self.serial(v)
        station = self.text(v, "Station", required=True)
        force = self.number(v, "Force_kN", required=True)
        at = self.ts(v, "TS", required=True)
        if serial is None or station is None or force is None or at is None:
            return []
        self.conflicts(serial, station, force)
        return [
            (
                "production_events",
                {
                    "station": station,
                    "serial_no": serial,
                    "event_type": "station_pass",
                    "ts": at,
                    "part_no": self.parts.get(serial),
                    "part_rev": None,
                    "work_order": None,
                    "result": None,
                    "tool_id": self.text(v, "DieID"),
                    "operator_id": self.text(v, "Opr"),
                    "ref": None,
                    "location": None,
                },
            ),
            (
                "process_parameters",
                {
                    "station": station,
                    "serial_no": serial,
                    "ts": at,
                    "parameter": self.tpl.measures.get(station, "press_force"),
                    "value": round(force, 3),
                    "unit": "kN",
                    "lsl": None,  # the plant's limits are joined when reading (masterdata)
                    "usl": None,
                },
            ),
        ]

    def conflicts(self, serial: str, station: str, force: float) -> None:
        prev = self.forces.get((serial, station))
        if prev is None:
            self.forces[(serial, station)] = (force, self.row)
        elif prev[0] != force:
            self.issue(
                "error",
                "conflicting_duplicate",
                f"Two different forces for one part at one station (row {prev[1]}).",
                column="Force_kN",
            )

    def row_genealogy(self, v: list[Any]) -> list[tuple[str, Record]]:
        serial = self.serial(v)
        kind = self.text(v, "CompType", required=True)
        lot = self.text(v, "LotNo", required=True)
        at = self.ts(v, "TS", required=True)
        if serial is None or kind is None or lot is None or at is None:
            return []
        return [
            (
                "material_consumption",
                {
                    "serial_no": serial,
                    "material_type": kind,
                    "lot_no": lot,
                    "supplier_code": self.text(v, "Supplier"),
                    "qty": self.number(v, "Qty"),
                    "uom": self.text(v, "UoM"),
                    "ts": at,
                },
            )
        ]

    def row_toolchanges(self, v: list[Any]) -> list[tuple[str, Record]]:
        station = self.text(v, "Station", required=True)
        start = self.ts(v, "Start", required=True)
        end = self.ts(v, "End")
        strokes = self.number(v, "Strokes")
        if station is None or start is None:
            return []
        return [
            (
                "equipment_events",
                {
                    "station": station,
                    "event_type": "tool_change",
                    "ts_start": start,
                    "ts_end": end,
                    "equipment_id": None,
                    "code": None,
                    "text": self.text(v, "Reason"),
                    "tool_out": self.text(v, "DieOut"),
                    "tool_in": self.text(v, "DieIn"),
                    "operator_id": self.text(v, "By"),
                    "counter": int(strokes) if strokes is not None else None,
                    "ref": None,
                },
            )
        ]

    def row_qc(self, v: list[Any]) -> list[tuple[str, Record]]:
        serial = self.serial(v)
        station = self.text(v, "ChkPt", required=True)
        raw = self.text(v, "Result", required=True)
        at = self.ts(v, "TS", required=True)
        inspector = self.text(v, "Inspector")
        if inspector is None:
            self.issue(
                "warning",
                "missing_inspector",
                "No inspector; the certification check can't use this row.",
                column="Inspector",
            )
        verdict = self.result(raw) if raw is not None else None
        if serial is None or station is None or verdict is None or at is None:
            return []
        result, code, raw_value = verdict
        return [
            (
                "quality_results",
                {
                    "station": station,
                    "serial_no": serial,
                    "check_code": self.tpl.check_codes.get(station),
                    "result": result,
                    "defect_code": code,
                    "raw_value": raw_value,
                    "inspector_id": inspector,
                    "ts": at,
                    "remarks": self.text(v, "Remarks"),
                },
            )
        ]

    def result(self, raw: str) -> tuple[str, str | None, str | None] | None:
        """OK -> pass; a known code -> fail; known free text -> fail + warning; a code nobody has
        explained yet -> fail as written, to explain after the import."""
        up, low = raw.upper(), raw.strip().lower()
        if up in PASSED:
            return ("pass", None, None)
        if up in self.rules.defect_codes:
            return ("fail", up, None)
        if up == "NG":
            self.issue(
                "error", "ng_without_code", "NG needs a defect code.", column="Result", value=raw
            )
            return None
        if low in self.rules.text_matches:
            code = self.rules.text_matches[low]
            self.issue(
                "warning",
                "defect_text_matched",
                f"Not in the code list; matched to {code} {self.rules.defect_codes[code]}. "
                "Change it in Plant settings if that's wrong.",
                column="Result",
                value=raw,
            )
            return ("fail", code, raw)
        if len(up) > MAX_CODE:
            self.issue(
                "error",
                "unknown_defect_code",
                "This is too long for a defect code. Put the code here and the text in Remarks.",
                column="Result",
                value=raw,
            )
            return None
        if up not in self.new_codes:
            self.new_codes.add(up)
            self.issue("info", "new_defect_code", f"New defect code {up}.", "Result", raw)
        return ("fail", up, None if raw == up else raw)
