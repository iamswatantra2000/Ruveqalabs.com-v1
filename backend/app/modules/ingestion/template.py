"""Mapping templates: how one plant's export maps onto our MES tables.

Slice 1 ships one built-in template, "Line 3 export v2" (the demo plant, mirrored from
database/seeds/demo_brk220/mapping/line3_export_v2.json and master_L3.xlsx). Master limits and
defect codes travel with the template until master-data import lands (Slice 3); templates
saved per tenant follow with the first pilot's export.
"""

import re
from dataclasses import dataclass, field
from typing import Literal


def norm(header: str) -> str:
    """Header key for matching: 'Force (kN)', 'force_kn' and 'FORCE KN' are the same column."""
    return re.sub(r"[^a-z0-9]", "", header.lower())


@dataclass(frozen=True)
class Col:
    name: str  # the header as the template knows it
    label: str  # how messages name it ("Serial", "Station")
    required: bool = False
    # Same quantity in another unit: header -> factor into this column's unit.
    alt_units: dict[str, tuple[str, float]] = field(default_factory=dict)
    kind: Literal["text", "time", "number"] = "text"


@dataclass(frozen=True)
class SheetSpec:
    name: str
    label: str  # the screen's name for it ("Process results")
    tables: tuple[str, ...]
    cols: tuple[Col, ...]

    def col(self, name: str) -> Col:
        return next(c for c in self.cols if c.name == name)


@dataclass(frozen=True)
class Limit:
    parameter: str
    unit: str
    lsl: float
    usl: float


@dataclass(frozen=True)
class Template:
    name: str
    line: str
    time_zone: str
    serial_prefix: str
    serial_digits: int
    default_part: str
    sheets: tuple[SheetSpec, ...]
    limits: dict[tuple[str, str], Limit]  # (part, station) -> limit
    defect_codes: dict[str, str]  # code -> name
    text_matches: dict[str, str]  # lower-case free text -> code
    check_codes: dict[str, str]  # QC check point -> check code

    @property
    def serial_example(self) -> str:
        return self.serial_prefix + "#" * self.serial_digits

    @property
    def serial_length(self) -> int:
        return len(self.serial_prefix) + self.serial_digits

    def sheet(self, name: str) -> SheetSpec | None:
        return next((s for s in self.sheets if s.name.lower() == name.strip().lower()), None)


_CODES = {"CRK-01": "Crack", "SCR-02": "Scratch", "DIM-03": "Dimension", "BUR-04": "Burr"}

LINE3_EXPORT_V2 = Template(
    name="Line 3 export v2",
    line="L3",
    time_zone="Asia/Kolkata",
    serial_prefix="BRK220-L3-",
    serial_digits=7,
    default_part="BRK-220",
    sheets=(
        SheetSpec(
            "Serials",
            "Parts",
            ("production_events",),
            (
                Col("SerialNo", "Serial", required=True),
                Col("PartNo", "Part", required=True),
                Col("PartRev", "Revision"),
                Col("WO", "Work order"),
                Col("StartTS", "Start time", kind="time"),
                Col("EndTS", "End time", required=True, kind="time"),
                Col("Status", "Status", required=True),
                Col("DispNo", "Dispatch"),
                Col("DispDate", "Dispatch date", kind="time"),
                Col("Loc", "Location"),
            ),
        ),
        SheetSpec(
            "PressLog",
            "Process results",
            ("production_events", "process_parameters"),
            (
                Col("SerialNo", "Serial", required=True),
                Col("Station", "Station", required=True),
                Col(
                    "Force_kN",
                    "Press force",
                    required=True,
                    alt_units={"Force_t": ("t", 9.807)},
                    kind="number",
                ),
                Col("TS", "Time", required=True, kind="time"),
                Col("DieID", "Die"),
                Col("Opr", "Operator"),
                Col("Shift", "Shift"),
            ),
        ),
        SheetSpec(
            "Genealogy",
            "Genealogy",
            ("material_consumption",),
            (
                Col("SerialNo", "Serial", required=True),
                Col("CompType", "Component type", required=True),
                Col("LotNo", "Lot", required=True),
                Col("Supplier", "Supplier"),
                Col("Qty", "Quantity", kind="number"),
                Col("UoM", "Unit"),
                Col("TS", "Time", required=True, kind="time"),
            ),
        ),
        SheetSpec(
            "ToolChanges",
            "Tool and die changes",
            ("equipment_events",),
            (
                Col("Station", "Station", required=True),
                Col("DieOut", "Die out"),
                Col("DieIn", "Die in"),
                Col("Start", "Start", required=True, kind="time"),
                Col("End", "End", kind="time"),
                Col("By", "Changed by"),
                Col("Reason", "Reason"),
                Col("Strokes", "Strokes", kind="number"),
            ),
        ),
        SheetSpec(
            "QC",
            "Inspections",
            ("quality_results",),
            (
                Col("SerialNo", "Serial", required=True),
                Col("ChkPt", "Check point", required=True),
                Col("Result", "Result", required=True),
                Col("Inspector", "Inspector"),
                Col("TS", "Time", required=True, kind="time"),
                Col("Remarks", "Remarks"),
            ),
        ),
    ),
    limits={
        ("BRK-220", "ST10"): Limit("press_force", "kN", 280, 340),
        ("BRK-220", "ST20"): Limit("press_force", "kN", 160, 195),
        ("BRK-220", "ST30"): Limit("press_force", "kN", 40, 58),
        ("BRK-220", "ST40"): Limit("marking_force", "kN", 0.8, 1.6),
    },
    defect_codes=_CODES,
    text_matches={"cracked": "CRK-01"} | {name.lower(): code for code, name in _CODES.items()},
    check_codes={"ST30": "VIS-CRK", "QLAB": "DIM-AUDIT"},
)

TEMPLATES = (LINE3_EXPORT_V2,)


def detect(sheet_names: list[str]) -> Template | None:
    """The template whose sheets best match the file's visible sheets (at least one)."""
    best, best_hits = None, 0
    for t in TEMPLATES:
        hits = sum(1 for n in sheet_names if t.sheet(n) is not None)
        if hits > best_hits:
            best, best_hits = t, hits
    return best
