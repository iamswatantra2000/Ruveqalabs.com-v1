"""Mapping templates: how one plant's export maps onto our MES tables.

Slice 1 ships one built-in template, "Line 3 export v2" (the demo plant, mirrored from
database/seeds/demo_brk220/mapping/line3_export_v2.json). A template says only where things are in
the file; what the plant's serials and defect codes mean comes from its settings (`Rules`, ADR-015).
Every other file goes through the columns a person matched (layouts.py, matched.py).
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
class Rules:
    """The plant's own settings an import is checked against. Empty = accept what the file says."""

    serial_example: str | None = None
    defect_codes: dict[str, str] = field(default_factory=dict)  # code -> name
    text_matches: dict[str, str] = field(default_factory=dict)  # lower-case text -> code


@dataclass(frozen=True)
class Template:
    name: str
    line: str
    sheets: tuple[SheetSpec, ...]
    check_codes: dict[str, str]  # QC check point -> check code
    measures: dict[str, str]  # station -> what its press force is called, if not "press_force"

    def sheet(self, name: str) -> SheetSpec | None:
        return next((s for s in self.sheets if s.name.lower() == name.strip().lower()), None)


LINE3_EXPORT_V2 = Template(
    name="Line 3 export v2",
    line="L3",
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
    check_codes={"ST30": "VIS-CRK", "QLAB": "DIM-AUDIT"},
    measures={"ST40": "marking_force"},
)

TEMPLATES = (LINE3_EXPORT_V2,)


def detect(sheets: list[tuple[str, list[str]]]) -> Template | None:
    """The template whose sheets best match the file's (name, headers), or None. A sheet counts
    when its name fits and at least half of its required columns are there: another plant's "QC"
    sheet is not ours."""
    best, best_hits = None, 0
    for t in TEMPLATES:
        hits = 0
        for name, headers in sheets:
            spec = t.sheet(name)
            if spec is None:
                continue
            have = {norm(h) for h in headers}
            need = [c for c in spec.cols if c.required]
            found = sum(any(norm(h) in have for h in (c.name, *c.alt_units)) for c in need)
            hits += found * 2 >= len(need)
        if hits > best_hits:
            best, best_hits = t, hits
    return best
