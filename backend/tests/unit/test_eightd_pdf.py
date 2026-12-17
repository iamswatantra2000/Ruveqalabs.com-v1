"""The 8D PDF builds from a minimal NCR and from one with findings, report and actions."""

from app.modules.eightd import pdf
from app.modules.eightd.service import SECTIONS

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
