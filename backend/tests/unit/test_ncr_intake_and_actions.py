"""Complaint reading keeps only quoted values; D5/D6 are built from the actions list."""

from dataclasses import dataclass
from datetime import date

from app.modules.eightd.service import action_sections
from app.modules.ncr import intake

DEFECTS = {"CRK-01": "Crack", "SCR-02": "Scratch"}
TEXT = (
    "Quality notification CC-2026-131. Hairline cracks on part BRK-220 at OEM-A. "
    "Serials: BRK220-L3-0047815, BRK220-L3-0047833."
)


def test_keep_quoted_drops_values_not_in_the_text() -> None:
    got = intake.keep_quoted(
        {
            "customer": "OEM-A",
            "complaint_ref": "CC-2026-999",  # invented
            "part_no": "BRK-220",
            "defect_code": "CRK-01",
            "description": "Cracks at the bend.",
            "serials": ["BRK220-L3-0047815", "BRK220-L3-9999999", "BRK220-L3-0047815"],
        },
        TEXT,
        DEFECTS,
    )
    assert got["customer"] == "OEM-A"
    assert got["complaint_ref"] == ""
    assert got["part_no"] == "BRK-220"
    assert got["serials"] == ["BRK220-L3-0047815"]


def test_keep_quoted_rejects_unknown_defect_codes() -> None:
    assert intake.keep_quoted({"defect_code": "XYZ-9"}, TEXT, DEFECTS)["defect_code"] == ""


def test_fake_reader_finds_ref_part_and_serials() -> None:
    got = intake.keep_quoted(intake.fake(TEXT, DEFECTS), TEXT, DEFECTS)
    assert got["complaint_ref"] == "CC-2026-131"
    assert got["defect_code"] == "CRK-01"
    assert "BRK220-L3-0047833" in got["serials"]


@dataclass
class A:
    kind: str
    title: str
    owner: str
    due_on: date
    check: str | None


def test_d5_needs_a_corrective_action_and_d6_a_check_on_each() -> None:
    only_preventive = action_sections(
        [A("preventive", "Update PFMEA", "QE", date(2026, 12, 31), "Audit")]
    )
    assert only_preventive["D5"]["accepted"] is False

    actions = [
        A(
            "corrective",
            "Interlock at 195 kN",
            "Maintenance",
            date(2026, 12, 20),
            "Trial at 196 kN",
        ),
        A("preventive", "Update PFMEA", "QE", date(2026, 12, 31), None),
    ]
    got = action_sections(actions)
    assert got["D5"]["accepted"] is True
    assert "1. Interlock at 195 kN. Owner: Maintenance. Due: 20 Dec 2026." in got["D5"]["text"]
    assert got["D6"]["accepted"] is False
    assert "Update PFMEA: check not set yet" in got["D6"]["text"]
