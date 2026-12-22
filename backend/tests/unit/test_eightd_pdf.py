"""The 8D PDF builds from a minimal NCR and from one with findings, report and actions."""

from typing import Any

from app.modules.eightd import pdf
from app.modules.eightd.service import SECTIONS, facts, finding_ids, for_customer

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


def test_the_customer_never_sees_an_inspectors_id() -> None:
    seen: dict[str, Any] = {
        "id": "F1",
        "kind": "inspector",
        "group": "escape",
        "label": 'Inspection by OP29 at ST30 let parts with the defect "Crack" through',
        "why": "OP29 passed 12 of the 21 bad parts. The other inspectors passed 2 of 154.",
        "decision": "confirmed",
        "evidence": [{"summary": "S1: VIS-CRK OK by OP29 at ST30", "id": "F1.E1"}],
    }
    ncr: dict[str, Any] = BASE | {
        "findings": {"factors": [seen, seen | {"label": "Inspection by OP2 at ST30 let it by"}]},
        "report": {
            "D1": {"text": "Team: OP29, QE07"},
            "D4": {"text": "Inspector OP29 passed them; OP2 and OP299 did not."},
        },
        "people": {"submitted_by": "QE07"},
    }
    out = for_customer(ncr)
    first = out["findings"]["factors"][0]
    assert first["label"].startswith("Inspection by Inspector A at ST30")
    assert first["evidence"][0]["summary"].endswith("by Inspector A at ST30")
    d4 = out["report"]["D4"]["text"]
    assert d4 == "Inspector A passed them; Inspector B and OP299 did not."
    assert out["report"]["D1"] == ncr["report"]["D1"] and out["people"] == ncr["people"]
    assert seen["why"].startswith("OP29")  # the app's own copy is untouched


def test_a_draft_is_never_told_an_unproven_cause_is_ruled_out() -> None:
    row = {"label": "Nut lot CL-3129", "why": "Could be chance."}
    found = {"factors": [], "ruled_out": [row | {"status": "not_proven"}, row]}
    assert list(finding_ids(found, "Asia/Kolkata", confirmed_only=True)) == ["R2"]
    agent = finding_ids(found, "Asia/Kolkata", confirmed_only=False)
    assert agent["R1"].startswith("Not proven") and agent["R2"].startswith("Ruled out")
