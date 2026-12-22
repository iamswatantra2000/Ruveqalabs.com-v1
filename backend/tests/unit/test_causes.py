"""The words of a finding name the defect on the NCR, not the demo's crack."""

from datetime import UTC, datetime
from typing import Any

from app.modules.investigation import causes

TZ = "Asia/Kolkata"


def _checks(serials: list[str], result: str, who: str) -> list[dict[str, Any]]:
    return [
        {
            "serial_no": s,
            "station": "ST10",
            "check_code": None,
            "result": result,
            "defect_code": "BUR-04" if result == "fail" else None,
            "inspector_id": who,
            "ts": datetime(2026, 12, 1, tzinfo=UTC),
            "source_row": 2,
            "import_job_id": "x",
        }
        for s in serials
    ]


def test_escape_names_the_real_defect() -> None:
    parts = [f"S{i}" for i in range(100)]
    rows: dict[str, list[dict[str, Any]]] = {
        "parts": [{"serial_no": s} for s in parts],
        "passes": [],
        "params": [],
        "lots": [],
        "events": [],
        "checks": _checks(parts[:5], "pass", "A1")
        + _checks(parts[5:15], "fail", "B2")
        + _checks(parts[15:], "pass", "B2"),
    }
    (named,) = causes.rank(rows, parts[:5], "BUR-04", TZ, 'the defect "Burr"')["factors"]
    assert named["label"] == 'Inspection by A1 at ST10 let parts with the defect "Burr" through'
    (other,) = causes.rank(rows, parts[:5], "BUR-04", TZ)["factors"]  # a code we have no words for
    assert other["label"] == "Inspection by A1 at ST10 let parts with the defect through"


def _plant(n: int, shift_of: dict[str, str]) -> dict[str, list[dict[str, Any]]]:
    """n parts on one station, operator by shift; no other factors."""
    parts = [f"P{i}" for i in range(n)]
    ts = datetime(2026, 12, 1, tzinfo=UTC)
    return {
        "parts": [{"serial_no": s} for s in parts],
        "passes": [
            {
                "serial_no": s,
                "station": "ST30",
                "equipment_id": None,
                "tool_id": None,
                "operator_id": shift_of.get(s, "OPA"),
                "ts_start": None,
                "ts": ts,
                "source_row": 2,
                "import_job_id": "x",
            }
            for s in parts
        ],
        "params": [],
        "lots": [],
        "events": [],
        "checks": [],
    }


def test_a_chance_split_of_few_returned_parts_is_not_ranked() -> None:
    # A third of the parts are OPB's; 3 of the 4 returned happen to be theirs: 1 in 9 by chance.
    shift_of = {f"P{i}": "OPB" for i in range(0, 300, 3)}
    rows = _plant(300, shift_of)
    returned = ["P0", "P3", "P6", "P1"]
    assert causes.rank(rows, returned, "X", TZ)["factors"] == []


def test_a_real_operator_cause_is_still_ranked() -> None:
    shift_of = {f"P{i}": "OPB" for i in range(0, 300, 3)}
    rows = _plant(300, shift_of)
    returned = [f"P{i}" for i in range(0, 60, 3)]  # 20 returned, all OPB's
    (top,) = causes.rank(rows, returned, "X", TZ)["factors"]
    assert top["key"] == "operator:ST30:OPB"


def test_escape_is_relative_to_the_other_inspectors() -> None:
    # Most bad parts are caught, so every miss rate is small: B2 misses 10 of 40 (25%), A1 2 of 80
    # (2.5%). The gap is under 30 points, but far beyond chance, so B2 is named and A1 is not.
    parts = [f"S{i}" for i in range(400)]
    returned = parts[:12]
    rows: dict[str, list[dict[str, Any]]] = {
        "parts": [{"serial_no": s} for s in parts],
        "passes": [],
        "params": [],
        "lots": [],
        "events": [],
        "checks": _checks(parts[:10], "pass", "B2")
        + _checks(parts[10:12], "pass", "A1")
        + _checks(parts[12:42], "fail", "B2")
        + _checks(parts[42:120], "fail", "A1")
        + _checks(parts[120:], "pass", "A1"),
    }
    found = causes.rank(rows, returned, "BUR-04", TZ)["factors"]
    esc = [f for f in found if f["group"] == "escape"]
    assert [f["key"] for f in esc] == ["inspector:ST10:B2"]


def test_what_could_be_chance_is_not_proven_rather_than_ruled_out() -> None:
    # OPB made 60% of the parts and all 4 returned ones: that could be chance, or the cause.
    rows = _plant(300, {f"P{i}": "OPB" for i in range(300) if i % 5 < 3})
    found = causes.rank(rows, ["P0", "P1", "P2", "P5"], "X", TZ)
    (row,) = [r for r in found["ruled_out"] if r["key"] == "operator:ST30:OPB"]
    assert found["factors"] == [] and row["status"] == "not_proven"
    assert "To settle it" in row["why"]
