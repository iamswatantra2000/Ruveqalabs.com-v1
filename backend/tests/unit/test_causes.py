"""The words of a finding name the defect on the NCR, not the demo's crack."""

from datetime import UTC, datetime
from typing import Any

from app.modules.investigation import causes
from app.modules.investigation.service import DEFECT_NAMES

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
    (named,) = causes.rank(rows, parts[:5], "BUR-04", TZ, DEFECT_NAMES["BUR-04"])["factors"]
    assert named["label"] == "Inspection by A1 at ST10 let parts with a burr through"
    (other,) = causes.rank(rows, parts[:5], "BUR-04", TZ)["factors"]  # a code we have no words for
    assert other["label"] == "Inspection by A1 at ST10 let parts with the defect through"
