"""Plant time: a file's times are read in the plant's zone, also on the nights clocks change."""

from datetime import UTC, datetime

import pytest

from app.core.times import plant_time
from app.modules.ingestion.reader import Sheet
from app.modules.ingestion.validate import Report, check


def _read(time_zone: str, *times: str) -> Report:
    head = ["SerialNo", "Station", "Force_kN", "TS"]
    rows = [(i, [f"BRK220-L3-{i:07d}", "ST10", 300.0, t]) for i, t in enumerate(times, start=2)]
    now = datetime(2026, 12, 7, tzinfo=UTC)
    return check([Sheet("PressLog", 1, head, rows)], [], now=now, time_zone=time_zone)


def _utc(r: Report) -> list[str]:
    return [f"{x['ts']:%d %H:%M}" for x in r.records["process_parameters"]]


def _changes(r: Report) -> list[int | None]:
    return [i.row for i in r.issues if i.code == "clock_change"]


@pytest.mark.parametrize(
    ("zone", "utc"),
    [
        ("Asia/Kolkata", "20 04:30"),
        ("Europe/Berlin", "20 09:00"),
        ("America/Chicago", "20 16:00"),
        ("Australia/Sydney", "19 23:00"),
    ],
)
def test_the_same_file_is_read_in_the_plants_zone(zone: str, utc: str) -> None:
    r = _read(zone, "20-11-2026 10:00")
    assert _utc(r) == [utc] and _changes(r) == []
    assert plant_time(r.records["process_parameters"][0]["ts"], zone) == "20 Nov 10:00"


def test_a_summer_and_a_winter_day_use_their_own_offset() -> None:
    assert _utc(_read("Europe/Berlin", "20-07-2026 10:00", "20-11-2026 10:00")) == [
        "20 08:00",
        "20 09:00",
    ]


def test_the_night_the_clocks_go_back_warns_and_loads() -> None:
    r = _read("Europe/Berlin", "25-10-2026 01:59", "25-10-2026 02:30", "25-10-2026 03:00")
    assert r.status == "ready" and _changes(r) == [3]
    assert _utc(r) == ["24 23:59", "25 00:30", "25 02:00"]


def test_the_night_the_clocks_go_forward_warns_and_loads() -> None:
    r = _read("America/Chicago", "08-03-2026 01:59", "08-03-2026 02:30", "08-03-2026 03:00")
    assert r.status == "ready" and _changes(r) == [3]
    assert plant_time(r.records["process_parameters"][1]["ts"], "America/Chicago") == "8 Mar 03:30"


def test_a_file_that_names_its_offset_is_believed() -> None:
    r = _read("Europe/Berlin", "2026-10-25T02:30:00+01:00")
    assert _utc(r) == ["25 01:30"] and _changes(r) == []
