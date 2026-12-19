"""The 8D PDF builds from a minimal NCR and from one with findings, report and actions."""

from app.modules.eightd import pdf
from app.modules.eightd.service import SECTIONS, facts

BASE = {
    "number": "NCR-T-1",
    "title": "Cracked part",
    "status": "closed",
    "customer": "OEM-A",
    "complaint_ref": "CC-1",
    "part_no": "P-1",
    "line": "L1",
    "time_zone": "Asia/Kolkata",
    "defect_code": "CRK-01",
    "created_at": "2026-12-01T10:00:00+00:00",
    "serials": ["S1", "S2"],
}


def test_minimal_ncr_builds_a_pdf() -> None:
    out = pdf.build(BASE)
    assert out.startswith(b"%PDF")


def test_full_ncr_builds_a_pdf() -> None:
    ncr = BASE | {
        "report": {k: {"text": f"{k} text", "source": "person"} for k in SECTIONS},
        "findings": {
            "factors": [
                {
                    "id": "F1",
                    "label": "Press force high",
                    "group": "occurrence",
                    "why": "14 of 14",
                    "decision": "confirmed",
                    "evidence": [
                        {
                            "id": "F1.E1",
                            "table": "process_parameters",
                            "source_row": 7,
                            "summary": "196 kN",
                        }
                    ],
                }
            ]
        },
        "actions": [
            {
                "kind": "corrective",
                "title": "Interlock",
                "owner": "Toolroom",
                "due_on": "2026-12-20",
                "status": "done",
                "evidence": "500 parts in limit",
            }
        ],
        "people": {"submitted_by": "QE07", "approved_by": "QH02", "closed_by": "QH02"},
        "submitted_at": "2026-12-02T10:00:00+00:00",
    }
    assert pdf.build(ncr).startswith(b"%PDF")


def test_a_plant_without_lines_never_shows_one() -> None:
    with_line, without = pdf.info_rows(BASE), pdf.info_rows(BASE | {"line": None})
    assert ("Line", "L1") in with_line
    assert "Line" not in dict(without) and len(without) == len(with_line) - 1
    assert "line" not in facts(BASE | {"line": None})["N2"]
    assert "line L1" in facts(BASE)["N2"]
    assert pdf.build(BASE | {"line": None}).startswith(b"%PDF")  # an odd number of rows


def test_the_summary_takes_a_missing_cause_from_the_accepted_5_why() -> None:
    whys = [
        {"part": "escape", "why": "Why did it pass?", "because": "It was not weighed."},
        {"part": "escape", "why": "Why not?", "because": "Only the first shot is."},
    ]
    d4 = {"text": "x", "source": "person", "accepted": True, "whys": whys}
    row = "Why it wasn't caught"
    assert dict(pdf.glance_rows(BASE | {"report": {"D4": d4}}))[row] == "Only the first shot is."
    draft = {"D4": d4 | {"accepted": False}}
    assert dict(pdf.glance_rows(BASE | {"report": draft}))[row] is None
    factor = {"id": "F1", "label": "No gauge", "group": "escape", "decision": "confirmed"}
    found = BASE | {"report": {"D4": d4}, "findings": {"factors": [factor]}}
    assert dict(pdf.glance_rows(found))[row] == "No gauge"
