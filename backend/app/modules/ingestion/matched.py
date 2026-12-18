"""Check a file through its matched columns (layouts.py); turn good rows into MES records.

One row can hold everything about a part (many plants export one wide sheet), so a row gives every
record its columns allow:
- a part that was made: one `completed` event per serial, at its last time in the file;
- a pass at a machine, when the row names a machine, tool or person;
- one value per measurement, one lot per lot column, one inspection.
A sheet with a check point and nothing about how the part was made is a list of checks, not of
parts. A file without a line column is kept as one line, "Not given".

A cell that can't be read in a column the trace doesn't need is left out with a warning: one "n/a"
must not block a week of parts. A result word we don't know is an error, never a guess.
"""

from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from app.modules.ingestion.formats import find
from app.modules.ingestion.issues import Issue
from app.modules.ingestion.layouts import FAIL, LABELS, PASS, as_clock, is_blank
from app.modules.ingestion.reader import Sheet
from app.modules.ingestion.template import Col, Rules, SheetSpec, Template
from app.modules.ingestion.validate import MAX_CODE, Record, Report, SheetCheck

NO_LINE, NO_MACHINE = "Not given", "line"
KINDS = {"time": "time", "measurement": "number"}
MADE = ("part_no", "location", "machine", "line", "tool", "lot")  # how the part was made
TABLES_OF = {
    "measurement": "process_parameters",
    "lot": "material_consumption",
    "result": "quality_results",
    "defect": "quality_results",
}


def check_matched(
    sheets: list[Sheet],
    notes: list[Issue],
    match: dict[str, Any],
    *,
    now: datetime,
    time_zone: str,
    rules: Rules | None = None,
    read_as: dict[str, str] | None = None,
) -> Report:
    """Same report as validate.check, plus `preview` (a row read back) and `parts`."""
    by_name = {s["name"]: s for s in match["sheets"]}
    used = [s for s in sheets if s.name in by_name and not by_name[s.name]["skip"]]

    def columns(sheet: Sheet) -> list[tuple[str, int]]:
        if sheet not in used:
            return []
        at = {k: i for i, k in enumerate(sheet.keys)}
        return [
            (KINDS[c["field"]], at[c["key"]])
            for c in by_name[sheet.name]["columns"]
            if c["field"] in KINDS
        ]

    fmt = find(sheets, columns, read_as or {})
    notes = notes + [Issue("info", code, message) for code, message in fmt.notes]
    report = Report(
        match["layout_name"] or "", [], notes, {}, questions=fmt.questions, pending=fmt.pending
    )
    for s in match["sheets"]:
        for header in s["missing"]:
            report.issues.append(
                Issue("info", "column_gone", f"{header} isn't in this file.", sheet=s["name"])
            )
    made: dict[str, Record] = {}
    parts: dict[str, str] = {}
    checks = [
        _MatchedCheck(by_name[s.name], s, report, parts, made, now, fmt, ZoneInfo(time_zone), rules)
        for s in used
    ]
    for c in sorted(checks, key=lambda c: c.only_checks):  # parts first: they name the part
        c.run()
    report.records["production_events"].extend(made.values())
    report.parts = len({x["serial_no"] for rows in report.records.values() for x in rows})
    return report


class _MatchedCheck(SheetCheck):
    def __init__(
        self,
        match: dict[str, Any],
        sheet: Sheet,
        report: Report,
        parts: dict[str, str],
        made: dict[str, Record],
        now: datetime,
        fmt: Any,
        tz: ZoneInfo,
        rules: Rules | None,
    ) -> None:
        cols = [c for c in match["columns"] if c["field"] and c["field"] != "ignore"]
        at = {k: i for i, k in enumerate(sheet.keys)}
        self.one: dict[str, str] = {c["field"]: c["header"] for c in cols}  # field -> header
        self.many = {f: [c for c in cols if c["field"] == f] for f in ("measurement", "lot")}
        self.only_checks = "check_point" in self.one and not any(f in self.one for f in MADE)
        tables = ["process_parameters"] if self.many["measurement"] else []
        tables += [t for f, t in TABLES_OF.items() if f in self.one and t not in tables]
        spec = SheetSpec(
            sheet.name,
            "Inspections" if self.only_checks else "Parts",
            tuple(tables if self.only_checks else ["production_events", *tables]),
            tuple(Col(c["header"], c["header"]) for c in cols),
        )
        tpl = Template("", NO_LINE, (spec,), {}, {})
        super().__init__(tpl, spec, sheet, report, parts, now, fmt, tz, rules or Rules())
        self.made = made
        self.idx = {c["header"]: at[c["key"]] for c in cols}
        self.seen_read: dict[str, dict[str, Any]] = {}
        self.codes_in_result = False
        if "result" in self.one and "defect" not in self.one:
            # With "OK" beside them, other words in the result column are defect codes.
            i = self.idx[self.one["result"]]
            self.codes_in_result = any(_word(r[i]) in PASS for _, r in sheet.rows)

    def map_columns(self) -> bool:
        return True  # done by the match

    def handler(self) -> Any:
        return self.row_part

    def run(self) -> None:
        super().run()
        self.report.preview.append(
            {"sheet": self.sheet.name, "rows": list(self.seen_read.values())}
        )

    # ---- cells ----
    def get(self, v: list[Any], field: str) -> str | None:
        name = self.one.get(field)
        if name is None or is_blank(self.raw(v, name)):
            return None
        return self.text(v, name)

    def time(self, v: list[Any]) -> datetime | None:
        name = self.one["time"]
        clock = self.one.get("clock")
        if clock is None or is_blank(self.raw(v, name)):
            return self.ts(v, name, required=True)
        of_day = self.raw(v, clock)
        t = None if is_blank(of_day) else as_clock(of_day)
        if t is None:
            if is_blank(of_day):
                self.missing(clock)
            else:
                self.issue("error", "not_a_real_time", f"Not a time of day ({of_day}).", clock)
            return None
        day = self.raw(v, name)
        s = int(t.total_seconds())
        row = list(v)
        if isinstance(day, str):
            hms = f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"
            row[self.idx[name]] = f"{day.split(' 00:00')[0].strip()} {hms}"
        elif isinstance(day, int | float):
            row[self.idx[name]] = int(day) + s / 86400
        else:
            row[self.idx[name]] = datetime(day.year, day.month, day.day) + timedelta(seconds=s)
        return self.ts(row, name, required=True)

    def value(self, v: list[Any], name: str) -> float | None:
        """A measurement; text that isn't a number is left out with a warning."""
        raw = self.raw(v, name)
        if is_blank(raw):
            return None
        before = len(self.report.issues)
        n = self.number(v, name)
        for i, found in enumerate(self.report.issues[before:], before):
            if found.code == "not_a_number":
                self.report.issues[i] = Issue(
                    "warning", "value_left_out", f"'{raw}' is not a number. Left out.",
                    self.sheet.name, self.row, name, raw,
                )  # fmt: skip
        return n

    def verdict(self, v: list[Any]) -> tuple[str, str | None, str | None] | None:
        """(pass | fail, defect code, text as written), or None when the row has no inspection."""
        said, why = self.get(v, "result"), self.get(v, "defect")
        if said is None:
            if why is None:
                return None
            return ("pass", None, None) if _word(why) in PASS else self.defect(why, "defect")
        word = _word(said)
        if word in PASS:
            if why and _word(why) not in PASS:
                self.issue(
                    "warning", "passed_with_defect",
                    f"The result is {said}, but a defect is given. Read as passed.",
                    self.one["defect"], why,
                )  # fmt: skip
                return ("pass", None, why)
            return ("pass", None, None)
        if word in FAIL:
            if why:
                return self.defect(why, "defect")
            self.issue(
                "warning", "failed_without_defect", "Failed, but no defect is given.",
                self.one["result"], said,
            )  # fmt: skip
            return ("fail", None, said)
        if self.codes_in_result:
            return self.defect(said, "result")
        self.issue(
            "error", "unknown_result",
            f"We don't know if '{said}' means passed or failed. Write OK or NG, or leave this "
            "column out.",
            self.one["result"], said,
        )  # fmt: skip
        return None

    def defect(self, text: str, field: str) -> tuple[str, str | None, str | None]:
        up, low = text.upper(), text.lower()
        if up in self.rules.defect_codes:
            return ("fail", up, None)
        if low in self.rules.text_matches:
            return ("fail", self.rules.text_matches[low], text)
        if len(up) > MAX_CODE:
            self.issue(
                "warning", "defect_too_long", "Too long for a defect code. Kept as a note.",
                self.one[field], text,
            )  # fmt: skip
            return ("fail", None, text)
        if up not in self.new_codes:
            self.new_codes.add(up)
            self.issue("info", "new_defect_code", f"New defect code {up}.", self.one[field], text)
        return ("fail", up, None if text == up else text)

    # ---- a row ----
    def row_part(self, v: list[Any]) -> list[tuple[str, Record]]:
        before = len(self.report.issues)
        serial = self.serial(v, self.one["serial"])
        at = self.time(v)
        values = [(c, self.value(v, c["header"])) for c in self.many["measurement"]]
        verdict = self.verdict(v)
        if serial is None or at is None or self.errors_in_row(before):
            return []
        got = {f: self.get(v, f) for f in LABELS if f in self.one and f not in ("serial", "time")}
        line = got.get("line") or NO_LINE
        station = got.get("machine") or got.get("line") or NO_MACHINE
        part = got.get("part_no") or self.parts.get(serial)
        if part:
            self.parts[serial] = part
        base: Record = {"line": line, "serial_no": serial, "ts": at}
        event: Record = {
            **base, "part_no": part, "part_rev": None, "work_order": None, "result": None,
            "tool_id": None, "operator_id": None, "ref": None, "location": None,
        }  # fmt: skip
        out: list[tuple[str, Record]] = []
        if not self.only_checks:
            self.complete(event, got.get("location"))
            if any(got.get(f) for f in ("machine", "tool", "operator")):
                done = {
                    **event, "station": station, "event_type": "station_pass",
                    "tool_id": got.get("tool"), "operator_id": got.get("operator"),
                }  # fmt: skip
                out.append(("production_events", done))
        lots = [(c, self.text(v, c["header"])) for c in self.many["lot"]
                if not is_blank(self.raw(v, c["header"]))]  # fmt: skip
        for c, lot in lots:
            # With several lots in a row we can't tell whose supplier it is.
            supplier = got.get("supplier") if len(self.many["lot"]) == 1 else None
            rec = {
                **base, "material_type": c["name"], "lot_no": lot, "supplier_code": supplier,
                "qty": None, "uom": None,
            }  # fmt: skip
            out.append(("material_consumption", rec))
        for c, n in values:
            if n is not None:
                rec = {
                    **base, "station": got.get("check_point") or station if self.only_checks
                    else station, "parameter": c["name"], "value": n, "unit": c["unit"],
                    "lsl": None, "usl": None,
                }  # fmt: skip
                out.append(("process_parameters", rec))
        if verdict:
            result, code, raw = verdict
            rec = {
                **base, "station": got.get("check_point") or station, "check_code": None,
                "result": result, "defect_code": code, "raw_value": raw,
                "inspector_id": got.get("operator") if self.only_checks else None,
                "remarks": got.get("remarks"),
            }  # fmt: skip
            out.append(("quality_results", rec))
        self.read_back(serial, at, got, lots, values, verdict)
        return out

    def complete(self, event: Record, location: str | None) -> None:
        """One finished part per serial: its last row's time, and the last location given."""
        old = self.made.get(event["serial_no"])
        new = {**event, "station": event["line"], "event_type": "completed", "location": location,
               "source_row": self.row}  # fmt: skip
        if old is None:
            self.made[event["serial_no"]] = new
            return
        first, last = (old, new) if new["ts"] >= old["ts"] else (new, old)
        for k in ("part_no", "location"):
            last[k] = last[k] or first[k]
        self.made[event["serial_no"]] = last

    def read_back(
        self, serial: str, at: datetime, got: dict[str, str | None], lots: list[Any],
        values: list[Any], verdict: tuple[str, str | None, str | None] | None,
    ) -> None:  # fmt: skip
        """The first row, and the first that failed, as they will be stored."""
        kind = "failed" if verdict and verdict[0] == "fail" else "first"
        if kind in self.seen_read:
            return
        facts: list[dict[str, Any]] = [{"label": LABELS["serial"], "value": serial}]
        for f in ("part_no", "time", "line", "machine", "tool"):
            if f == "time":
                facts.append({"label": LABELS[f], "at": at.isoformat()})
            elif got.get(f):
                facts.append({"label": LABELS[f], "value": got[f]})
        for c, lot in lots:
            label = LABELS["lot"] if len(self.many["lot"]) == 1 else c["header"]
            facts.append({"label": label, "value": lot})
        facts += [
            {"label": LABELS[f], "value": got[f]}
            for f in ("supplier", "operator", "location", "check_point")
            if got.get(f)
        ]
        for c, n in values:
            if n is not None:
                shown = f"{n:.15g}" + (f" {c['unit']}" if c["unit"] else "")
                facts.append({"label": c["name"], "value": shown})
        if verdict:
            result, code, raw = verdict
            why = self.rules.defect_codes.get(code, code) if code else raw
            said = "Passed" if result == "pass" else "Failed"
            facts.append({"label": LABELS["result"], "value": said})
            if result == "fail" and code:
                facts.append({"label": LABELS["defect"], "value": why})
        if got.get("remarks"):
            facts.append({"label": LABELS["remarks"], "value": got["remarks"]})
        self.seen_read[kind] = {"kind": kind, "row": self.row, "facts": facts}


def _word(v: Any) -> str:
    return "" if v is None else str(v).strip().casefold()
