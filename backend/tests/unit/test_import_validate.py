"""Slice 1: the import check reproduces Tanvi's expected report row for row, and turns the
fixed week-47 export into the records the answer key counts."""

from datetime import UTC, datetime

import pytest

from app.modules.ingestion.reader import FileBlocked, read_workbook
from app.modules.ingestion.template import Rules
from app.modules.ingestion.validate import Report, check
from scripts.demo_plant import DEFECTS, SERIAL_EXAMPLE
from tests.demo_data import BROKEN, WEEK47, WEEK47_FIXED, expected, issue_key, needs_generated

RULES = Rules(
    SERIAL_EXAMPLE,
    {code: name for code, (name, _) in DEFECTS.items()},
    {w: code for code, (name, words) in DEFECTS.items() for w in (name.lower(), *words)},
)
NOW = datetime(2026, 12, 7, 10, tzinfo=UTC)  # the demo story's "today"


def _check(data: bytes) -> Report:
    sheets, notes = read_workbook(data)
    return check(sheets, notes, now=NOW, time_zone="Asia/Kolkata", rules=RULES)


@needs_generated
def test_screen_file_report_matches_the_expected_report() -> None:
    report = _check(WEEK47.read_bytes())
    exp = expected()
    s = report.summary()
    assert (s["rows_checked"], s["ready"], s["warnings"], s["errors"]) == (78798, 78612, 164, 22)
    assert {n: x["rows"] for n, x in s["by_sheet"].items()} == exp["sheet_rows"]
    got = [issue_key(i.to_dict()) for i in report.issues if i.level != "info"]
    assert sorted(got, key=str) == sorted(map(issue_key, exp["issues"]), key=str)
    # Messages are the ones the Validate screen shows.
    first = next(i for i in report.issues if i.row == 4118)
    assert first.message == "Not a real date. November has 30 days. Use DD-MM-YYYY."
    assert [x["label"] for x in report.sheets] == [
        "Parts", "Process results", "Genealogy", "Tool and die changes", "Inspections",
    ]  # fmt: skip


@needs_generated
def test_fixed_file_gives_the_answer_key_counts() -> None:
    report = _check(WEEK47_FIXED.read_bytes())
    assert report.errors == 0 and report.warnings == 164
    rec = report.records
    events = rec["production_events"]
    assert sum(e["event_type"] == "completed" for e in events) == 9840
    assert sum(e["event_type"] == "station_pass" for e in events) == 39360
    assert len(rec["process_parameters"]) == 39360
    assert len(rec["material_consumption"]) == 19680
    assert len(rec["equipment_events"]) == 6
    assert len(rec["quality_results"]) == 9912
    matched = [q for q in rec["quality_results"] if q["raw_value"] == "cracked"]
    assert len(matched) == 164 and {q["defect_code"] for q in matched} == {"CRK-01"}

    # Known answer: 529 ST20 forces over the 195 kN limit, all on die T-42 from 20 Nov 21:55.
    st20 = [p for p in rec["process_parameters"] if p["station"] == "ST20"]
    assert {(p["parameter"], p["unit"]) for p in st20} == {("press_force", "kN")}
    over = [p for p in st20 if p["value"] > 195]
    assert len(over) == 529
    assert min(p["ts"] for p in over) >= datetime(2026, 11, 20, 16, 25, tzinfo=UTC)  # 21:55 IST

    # Stored in UTC: Sat 14 Nov 06:00 IST .. Sat 21 Nov 22:00 IST.
    times = [p["ts"] for p in rec["process_parameters"]]
    assert min(times) >= datetime(2026, 11, 14, 0, 30, tzinfo=UTC)
    assert max(times) <= datetime(2026, 11, 21, 16, 30, tzinfo=UTC)


IN_SCOPE = [
    "mini_clean.xlsx",
    "b02_dates.xlsx",
    "b03_missing.xlsx",
    "b04_serials.xlsx",
    "b05_defect_codes.xlsx",
    "b06_duplicates.xlsx",
    "b10_layout.xlsx",
    "b11_units.xlsx",
]


@pytest.mark.parametrize("name", IN_SCOPE)
def test_broken_variant_gives_the_expected_issues(name: str) -> None:
    report = _check((BROKEN / name).read_bytes())
    want = {issue_key(i) for i in expected()["variants"][name]["issues"] if i["level"] != "ok"}
    got = {issue_key(i.to_dict()) for i in report.issues}
    assert want <= got, f"missing: {want - got}"
    # Nothing else is flagged as a problem.
    assert {k for k in got - want if k[0] in ("error", "warning")} == set()


@pytest.mark.parametrize(
    ("name", "code"),
    [
        ("b13_not_a_workbook.xlsx", "not_excel_or_csv"),
        ("b13_empty.xlsx", "no_rows"),
        ("b12_csv_locale.csv", "csv_not_yet"),
    ],
)
def test_files_that_cant_be_checked_are_blocked(name: str, code: str) -> None:
    with pytest.raises(FileBlocked) as exc:
        read_workbook((BROKEN / name).read_bytes())
    assert exc.value.code == code
