"""What the columns of a file we've never seen hold: guesses, a person's answers, saved layouts.

Pure functions over read sheets and plain dicts (stored as JSON on the import and the layout).
A column is matched for the person only when its name, or its values, make it clear; otherwise it
stays empty and is asked. Matching is code, not AI: the same file always gets the same answer and
no plant data leaves the system.

`match` (on the import): {"layout_id", "layout_name", "confirmed", "sheets": [{"name", "rows",
"skip", "layout_sheet", "columns": [{"key", "header", "samples", "distinct", "clock", "field",
"name", "unit", "asked"}]}]}. A saved layout keeps only {"name", "skip", "columns": {key: {"field",
"name", "unit"}}} for each sheet.
"""

import re
from collections import Counter
from datetime import date, datetime, time, timedelta
from typing import Any, Literal

from app.core.errors import AppError
from app.modules.ingestion.formats import DT_RE, MONTH_RE, read_number
from app.modules.ingestion.reader import Sheet

FieldId = Literal[
    "serial", "part_no", "location", "time", "clock", "machine", "line", "operator", "tool",
    "lot", "supplier", "result", "defect", "measurement", "check_point", "remarks", "ignore",
    "made_lot", "qty", "time_start", "station", "qty_checked", "qty_failed", "tool_out", "tool_in",
]  # fmt: skip
LABELS: dict[str, str] = {
    "serial": "Serial number",
    "made_lot": "Production lot",
    "qty": "Pieces",
    "part_no": "Part number",
    "location": "Location",
    "time": "Time",
    "time_start": "Start time",
    "clock": "Time of day",
    "station": "Operation",
    "machine": "Machine",
    "line": "Line",
    "operator": "Staff ID",
    "tool": "Tool or mould",
    "tool_out": "Tool taken out",
    "tool_in": "Tool put in",
    "lot": "Material lot",
    "supplier": "Supplier",
    "result": "Result",
    "defect": "Defect",
    "qty_checked": "Pieces checked",
    "qty_failed": "Pieces failed",
    "check_point": "Check point",
    "remarks": "Remarks",
}
REPEATS = ("measurement", "lot", "ignore")  # every other field belongs to one column of a sheet
SAME_LAYOUT = 0.7  # of the layout's columns must be in the file to call it the same layout
MAX_NAME, MAX_UNIT = 60, 20

PASS = frozenset(
    "ok pass passed good accept accepted conforming i.o. io i.o gut bon conforme okay 合格".split()
)
FAIL = frozenset(
    "ng nok fail failed bad reject rejected nonconforming n.i.o. nio n.i.o ko nc "
    "mauvais 不合格".split()
)
NOTHING = frozenset(("", "-", "--", "---", "n/a", "na", "null", "none", "#n/a", "nan"))


# Clear names only, best first. "Part" alone is left out: it can be a number or a serial.
NAMES: dict[str, tuple[str, ...]] = {
    "serial": (
        "serialnumber", "serialno", "serialnr", "serial", "sn", "partid", "partserial", "unitid",
        "dmc", "seriennummer", "seriennr", "numerodeserie", "numérodesérie",
        "númerodeserie", "序列号",
    ),
    "part_no": (
        "partnumber", "partno", "partnr", "product", "productno", "productcode", "itemno",
        "itemcode", "model", "sku", "teilenummer", "artikelnummer",
        "referencia", "référence",
    ),
    "time": (
        "timestamp", "datetime", "finished", "finishedat", "endtime", "endts", "end", "completed",
        "completedat", "productiontime", "producedat", "time", "ts", "date", "checkedat",
        "testtime", "zeitstempel", "endzeit", "datum", "fecha", "horodatage", "data", "日期",
    ),
    "time_start": (
        "start", "starttime", "startts", "startedat", "started", "begin", "startzeit", "inicio",
        "début",
    ),
    "clock": ("time", "timeofday", "uhrzeit", "zeit", "hora", "heure", "ora"),
    "machine": (
        "machine", "machineid", "machineno", "machinename", "station", "stationid", "equipment",
        "equipmentid", "workcenter", "workcentre", "maschine", "maquina", "máquina",
        "macchina",
    ),
    "station": ("operation", "station", "stationid", "process", "processstep", "arbeitsgang"),
    "line": ("line", "lineid", "productionline", "linie", "linea", "línea", "ligne"),
    "operator": (
        "operator", "operatorid", "opr", "staffid", "employeeid", "inspector", "inspectorid",
        "checkedby", "bediener", "operador", "opérateur",
    ),
    "tool_in": ("toolin", "newtool", "diein", "newdie", "mouldin", "newmould", "moldin", "newmold"),
    "tool_out": (
        "toolout", "oldtool", "dieout", "olddie", "mouldout", "oldmould", "moldout", "oldmold",
    ),
    "tool": (
        "tool", "toolid", "toolno", "mould", "mold", "mouldid", "moldid", "mouldno", "moldno",
        "die", "dieid", "dieno", "werkzeug", "molde", "moule", "stampo",
    ),
    "lot": (
        "materiallot", "lot", "lotno", "lotnumber", "batch", "batchno", "batchnumber",
        "materialbatch", "rawmateriallot", "heatno", "charge", "chargennummer", "lote",
    ),
    "supplier": ("supplier", "supplierid", "vendor", "lieferant", "proveedor", "fournisseur"),
    "location": ("location", "loc", "warehouse", "stocklocation", "lagerort", "ubicación"),
    "result": (
        "result", "judgement", "judgment", "okng", "passfail", "verdict", "ergebnis", "resultado",
        "résultat", "判定",
    ),
    "defect": (
        "defect", "defectcode", "defectid", "failurecode", "rejectcode", "faultcode",
        "fehlercode", "defecto", "défaut",
    ),
    "check_point": ("checkpoint", "checkpt", "chkpt", "inspectionpoint", "point", "prüfpunkt"),
    "remarks": ("remarks", "remark", "comment", "comments", "note", "notes", "bemerkung"),
}  # fmt: skip
_LOT_NUMBER = frozenset((*NAMES["lot"], "lotid", "batchid", "lotserial"))
_QUANTITY = frozenset(("qty", "quantity", "pieces", "pcs", "lotsize", "menge", "cantidad"))
# Only in a file that counts pieces by lot: "Checked" beside one serial is a person or a tick.
_LOT_COUNTS = {
    "qty": _QUANTITY,
    "qty_checked": frozenset(("qtychecked", "checked", "inspected", "samplesize", "qtyinspected")),
    "qty_failed": frozenset(
        ("qtyfailed", "failed", "rejects", "rejected", "ngqty", "qtyng", "defectqty", "ausschuss")
    ),
}
COUNTS = tuple(_LOT_COUNTS)

_UNITS = frozenset(
    "kN N MN mm cm m µm μm um in bar mbar psi MPa kPa Pa °C °F C F K s ms sec min h % rpm Nm N·m "
    "N.m kg g mg lb V mV A mA W kW Hz kHz J kJ l ml L mL t l/min mm/s kg/h Ra HRC HV HB".split()
)
_SAFE_SUFFIX = frozenset(u for u in _UNITS if len(u) > 1 and u not in ("in", "min", "Ra"))


def name_and_unit(header: str) -> tuple[str, str] | None:
    """'Melt temp (°C)' -> ('Melt temp', '°C'), 'Force_kN' -> ('Force', 'kN'); else None."""
    h = header.strip()
    m = re.fullmatch(r"(.+?)[\s_]*[(\[]\s*([^()\[\]]+?)\s*[)\]]", h)
    if not (m and m[2] in _UNITS):
        m = re.fullmatch(r"(.+?)[\s_]+(\S+)", h)
        if not (m and m[2] in _SAFE_SUFFIX):
            return None
    name = re.sub(r"[\s_]+", " ", m[1]).strip()
    return (name[:1].upper() + name[1:])[:MAX_NAME], m[2]


def is_blank(v: Any) -> bool:
    return v is None or (isinstance(v, str) and v.strip().lower() in NOTHING)


def as_clock(v: Any) -> timedelta | None:
    """A time of day with no date: 14:05, 2:05 PM, or Excel's own time."""
    if isinstance(v, timedelta):
        return v if timedelta(0) <= v < timedelta(days=1) else None
    if isinstance(v, time):
        return timedelta(hours=v.hour, minutes=v.minute, seconds=v.second)
    if isinstance(v, float) and 0 <= v < 1:
        return timedelta(seconds=round(v * 86400))
    m = re.fullmatch(
        r"(\d{1,2}):(\d{2})(?::(\d{2})(?:[.,]\d+)?)?\s*(?:([AP])\.?M\.?)?", str(v).strip(), re.I
    )
    if not m:
        return None
    hh, mm, ss = int(m[1]), int(m[2]), int(m[3] or 0)
    if m[4]:
        if not 1 <= hh <= 12:
            return None
        hh = hh % 12 + (12 if m[4].upper() == "P" else 0)
    if hh > 23 or mm > 59 or ss > 59:
        return None
    return timedelta(hours=hh, minutes=mm, seconds=ss)


def _is_time(v: Any) -> bool:
    if isinstance(v, date):  # and datetime
        return True
    s = str(v).strip()
    if DT_RE.match(s) or MONTH_RE.fullmatch(s):
        return True
    if not re.match(r"\d{4}[-/]\d{2}[-/]\d{2}", s):
        return False
    try:
        datetime.fromisoformat(s.replace("/", "-"))
    except ValueError:
        return False
    return True


def _is_number(v: Any) -> bool:
    if isinstance(v, bool):
        return False
    return isinstance(v, int | float) or (isinstance(v, str) and read_number(v) is not None)


def _show(v: Any) -> str:
    if isinstance(v, datetime):
        return f"{v:%Y-%m-%d %H:%M}"
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).strip()[:40]


def describe(sheet: Sheet) -> list[dict[str, Any]]:
    """Each named column of a sheet with its first values. Blank columns are left out: there is
    nothing to ask about, and if a later file fills one it is asked then."""
    out = []
    for i, header in enumerate(sheet.headers):
        values = (
            [r[i] for _, r in sheet.rows if i < len(r) and not is_blank(r[i])] if header else []
        )
        if not values:
            continue
        counts = Counter(_show(v) for v in values)
        some = values[:500]
        out.append(
            {
                "key": sheet.keys[i],
                "header": header,
                "samples": list(counts)[:3],
                "distinct": len(counts),
                "clock": all(as_clock(v) is not None for v in some),
                "time": all(_is_time(v) for v in some),
                "number": all(_is_number(v) for v in some),
                "field": None,
                "name": None,
                "unit": None,
                "asked": True,
            }
        )
    return out


def _guess(columns: list[dict[str, Any]]) -> None:
    """Fill in `field` where the name or the values make it clear."""
    for field, names in NAMES.items():
        fits = []
        for c in columns:
            k = re.sub(r"\d+$", "", c["key"]) if c["key"] not in names else c["key"]
            if k not in names or c["field"]:
                continue
            if (field in ("time", "time_start")) != c["time"] or (field == "clock") != c["clock"]:
                continue
            if field == "result" and not any(s.casefold() in PASS | FAIL for s in c["samples"]):
                continue
            fits.append((names.index(k), c))
        fits.sort(key=lambda x: x[0])
        if fits and (len(fits) == 1 or fits[0][0] < fits[1][0]):
            fits[0][1]["field"] = field
    if not any(c["field"] == "time" for c in columns):
        times = [c for c in columns if c["time"] and not c["field"]]
        if len(times) == 1:
            times[0]["field"] = "time"
    when = next((c for c in columns if c["field"] == "time"), None)
    for c in columns:
        # A time of day only means something next to a column of plain dates.
        if c["field"] == "clock" and (when is None or not _dates_only(when)):
            c["field"] = None
        if not c["field"] and c["number"] and (found := name_and_unit(c["header"])):
            c["field"], (c["name"], c["unit"]) = "measurement", found


def _guess_lots(columns: list[dict[str, Any]]) -> None:
    """A sheet with a lot number and a count of pieces, and no serial, counts pieces by lot: the
    lot is what was made, not a material that went in."""
    if any(c["field"] == "serial" for c in columns):
        return
    lots = [c for c in columns if c["field"] == "lot"]
    pieces = [c for c in columns if c["key"] in _QUANTITY and c["number"]]
    if len(lots) != 1 or len(pieces) != 1:
        return
    lots[0]["field"] = "made_lot"
    for field, names in _LOT_COUNTS.items():
        fits = [c for c in columns if c["key"] in names and c["number"]]
        if len(fits) == 1:
            fits[0].update(field=field, name=None, unit=None)


def _dates_only(column: dict[str, Any]) -> bool:
    return all(":" not in s or s.endswith(" 00:00") for s in column["samples"])


def _fit(columns: list[dict[str, Any]], sheet_name: str, saved: dict[str, Any]) -> float:
    """How well a sheet and a saved one cover each other; 0 when it isn't the same layout.
    Both ways, or a small layout found whole inside a wide file would tie with the exact one."""
    have, want = {c["key"] for c in columns}, saved["columns"]
    if not want:
        return 0.0
    if any(m["field"] in ("serial", "time") and k not in have for k, m in want.items()):
        return 0.0
    both = len(have & want.keys())
    if both / len(want) < SAME_LAYOUT:
        return 0.0
    return both / len(want) + both / len(have) + (0.1 if sheet_name == saved["name"] else 0)


def propose(sheets: list[Sheet], layouts: list[dict[str, Any]]) -> dict[str, Any]:
    """Match a file with the plant's saved layouts (newest first), or guess its columns."""
    described = [(s, describe(s)) for s in sheets if s.rows]
    best: tuple[float, dict[str, Any], list[int | None]] | None = None
    for lay in layouts:
        score, where = 0.0, []
        for s, cols in described:
            fits = [_fit(cols, s.name, saved) for saved in lay["sheets"]]
            top = max(fits, default=0.0)
            where.append(fits.index(top) if top else None)
            score += top
        if score and (best is None or score > best[0]):
            best = (score, lay, where)
    out: list[dict[str, Any]] = []
    for n, (s, cols) in enumerate(described):
        at = best[2][n] if best else None
        saved = best[1]["sheets"][at] if best and at is not None else None
        known = saved["columns"] if saved else {}
        new = [c for c in cols if c["key"] not in known]
        _guess(new)
        if saved is None:
            _guess_lots(new)
        taken = {m["field"] for m in known.values()}
        for c in new:
            if c["field"] in taken and c["field"] not in REPEATS:
                c["field"] = None
            # In a known layout a new column is always asked, with the guess filled in.
            c["asked"] = saved is not None and not saved["skip"] or c["field"] is None
        for c in cols:
            if c["key"] in known:
                said = known[c["key"]]
                c.update(field=said["field"], name=said["name"], unit=said["unit"], asked=False)
            del c["time"], c["number"]
        out.append(
            {
                "name": s.name,
                "rows": len(s.rows),
                "skip": bool(saved and saved["skip"]),
                "layout_sheet": at,
                "missing": [m["header"] for k, m in known.items() if k not in s.keys],
                "columns": cols,
            }
        )
    layout = best[1] if best else None
    return {
        "layout_id": layout["id"] if layout else None,
        "layout_name": layout["name"] if layout else None,
        "confirmed": bool(layout and layout["confirmed"]),
        "answered": layout is not None
        and all(s["skip"] or not any(c["asked"] for c in s["columns"]) for s in out)
        and all(s["layout_sheet"] is not None for s in out),
        "sheets": out,
    }


def _bad(message: str, sheet: str | None = None, column: str | None = None) -> AppError:
    return AppError(422, "columns_unclear", message, {"sheet": sheet, "column": column})


def answer(match: dict[str, Any], answers: list[dict[str, Any]]) -> dict[str, Any]:
    """The match with a person's answers put in; AppError when they don't describe a part."""
    by_sheet = {a["name"]: a for a in answers}
    if by_sheet.keys() != {s["name"] for s in match["sheets"]} or len(by_sheet) != len(answers):
        raise _bad("Answer for every sheet of the file.")
    sheets = []
    for s in match["sheets"]:
        a = by_sheet[s["name"]]
        if a["skip"]:
            sheets.append({**s, "skip": True})
            continue
        said = {c["key"]: c for c in a["columns"]}
        cols = []
        for c in s["columns"]:
            got = said.get(c["key"])
            if got is None:
                raise _bad(f"Say what {c['header']} holds.", s["name"], c["header"])
            field = got["field"]
            name = " ".join((got.get("name") or "").split()) if field == "measurement" else ""
            unit = (got.get("unit") or "").strip() if field == "measurement" else ""
            if field == "measurement" and not name:
                raise _bad(f"Name what {c['header']} measures.", s["name"], c["header"])
            cols.append({**c, "field": field, "name": name or None, "unit": unit or None})
        _require_parts(s["name"], cols)
        _name_lots(cols)
        sheets.append({**s, "skip": False, "columns": cols})
    if all(s["skip"] for s in sheets):
        raise _bad("Keep at least one sheet.")
    return {**match, "sheets": sheets, "answered": True}


def _require_parts(sheet: str, cols: list[dict[str, Any]]) -> None:
    used = Counter(c["field"] for c in cols)
    for field, n in used.items():
        if n > 1 and field not in REPEATS:
            raise _bad(f"Two columns are matched to {LABELS[field]}. Keep one.", sheet)
    if used["tool_in"] or used["tool_out"]:
        _require_changes(sheet, used)
        return
    names = Counter(c["name"].casefold() for c in cols if c["field"] == "measurement")
    if names and max(names.values()) > 1:
        raise _bad("Two measurements have the same name. Give each its own.", sheet)
    serial = next((c for c in cols if c["field"] == "serial"), None)
    if serial and used["made_lot"]:
        raise _bad("Each row is one part or one lot. Keep the serial number or the lot.", sheet)
    if serial is None and not used["made_lot"]:
        raise _bad("Say which column is the serial number, or the production lot.", sheet)
    if not used["time"]:
        raise _bad("Say which column is the time. Without it, parts can't be traced.", sheet)
    if serial is None:
        if not used["qty"]:
            raise _bad("Say which column is the number of pieces in each lot.", sheet)
        return
    if any(used[f] for f in COUNTS):
        raise _bad(
            "Pieces are counted by lot. Match the lot number to Production lot, or leave the "
            "pieces out.",
            sheet,
        )
    pieces = [c for c in cols if c["key"] in _QUANTITY and set(c["samples"]) - {"0", "1"}]
    if serial["key"] in _LOT_NUMBER or (pieces and serial["key"] not in NAMES["serial"]):
        raise AppError(
            422,
            "lot_as_serial",
            f"{serial['header']} looks like a lot of several pieces, not one part. Match it to "
            "Production lot, and say which column is the pieces.",
            {"sheet": sheet, "column": serial["header"]},
        )


def _require_changes(sheet: str, used: Counter[Any]) -> None:
    """A list of tool changes: no part, but a machine, a time and the tool that went in."""
    if used["serial"] or used["made_lot"]:
        raise _bad(
            "A list of tool changes has no part number in its rows. Match the tool to Tool or "
            "mould instead.",
            sheet,
        )
    if not used["tool_in"]:
        raise _bad("Say which column is the tool that was put in.", sheet)
    if not used["time"] and not used["time_start"]:
        raise _bad("Say when each tool was changed.", sheet)
    if not used["machine"] and not used["station"]:
        raise _bad("Say which machine each tool change was on.", sheet)


def _name_lots(cols: list[dict[str, Any]]) -> None:
    """One lot column is "material"; several are told apart by their header: Resin lot -> resin."""
    lots = [c for c in cols if c["field"] == "lot"]
    for c in lots:
        c["name"] = "material"
        if len(lots) > 1:
            words = re.sub(r"[\W_]+", " ", c["header"]).strip()
            short = re.sub(r"\b(lot|batch|charge|no|nr|number|id)\b", "", words, flags=re.I)
            c["name"] = " ".join(short.split()).lower() or words.lower()
    if len({c["name"] for c in lots}) < len(lots):
        for c in lots:
            c["name"] = re.sub(r"\s+", " ", c["header"].replace(":", " ")).strip().lower()


def to_save(match: dict[str, Any], saved: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The layout's sheets after these answers: new columns join, changed ones are replaced."""
    out = [dict(s) for s in saved]
    for s in match["sheets"]:
        cols = {
            c["key"]: {k: c[k] for k in ("header", "field", "name", "unit")}
            for c in s["columns"]
            if c["field"]
        }
        at = s["layout_sheet"]
        old = out[at]["columns"] if at is not None else {}
        row = {"name": s["name"], "skip": s["skip"], "columns": {**old, **cols}}
        if at is None:
            s["layout_sheet"] = len(out)
            out.append(row)
        else:
            out[at] = row
    return out


def suggest_name(match: dict[str, Any], file_name: str, taken: set[str]) -> str:
    """A name this plant doesn't use yet: 'IM-1 export', then 'IM-1 export 2'."""
    base = _describe_file(match, file_name)
    name, n = base[:MAX_NAME], 2
    while name in taken:
        name, n = f"{base[: MAX_NAME - 4]} {n}", n + 1
    return name


def _describe_file(match: dict[str, Any], file_name: str) -> str:
    """'IM-1 export' when the file is from one machine, else the file's name without its dates."""
    for s in match["sheets"]:
        for c in s["columns"]:
            if not s["skip"] and c["field"] == "machine" and c["distinct"] == 1:
                return f"{c['samples'][0]} export"
    stem = re.sub(r"\.[^.]+$", "", file_name)
    stem = re.sub(r"[\s_-]*\d{4,}([-_.]\d+)*", "", stem).replace("_", " ").strip()
    return stem or "Plant export"
