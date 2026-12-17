"""Numbers and dates typed as text: read the one clear way, follow the file, or ask. Never guess."""

import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

import pytest

from app.modules.ingestion.formats import read_number, slash_order
from app.modules.ingestion.reader import Sheet, read_workbook
from app.modules.ingestion.validate import Report, check
from tests.demo_data import BROKEN

NOW = datetime(2026, 12, 7, 10, tzinfo=UTC)
DATE = re.compile(r"^(\d\d)-(\d\d)-(\d{4})(?: (\d\d):(\d\d)(:\d\d)?)?$")


@pytest.mark.parametrize(
    ("text", "value", "decimal"),
    [
        ("319", 319, None),
        ("-12.5", -12.5, "."),
        ("12,5", 12.5, ","),
        ("0,352", 0.352, ","),
        ("1,234.5", 1234.5, "."),
        ("1.234,5", 1234.5, ","),
        ("1,234,567", 1234567, "."),
        ("12,34,567.8", 1234567.8, "."),  # Indian groups
        ("1,82,440", 182440, "."),
        ("1 234,5", 1234.5, ","),
        ("1'234.5", 1234.5, "."),
        ("1.5e3", 1500, None),
    ],
)
def test_clear_numbers(text: str, value: float, decimal: str | None) -> None:
    n = read_number(text)
    assert n is not None and not n.unclear
    assert n.value == pytest.approx(value) and n.decimal == decimal


@pytest.mark.parametrize(
    "text", ["", "abc", "12 5", "1,2,3", "1.2.3,4", "12,", "nan", "inf", "5 kN"]
)
def test_not_numbers(text: str) -> None:
    assert read_number(text) is None


def test_unclear_number_keeps_both_readings() -> None:
    n = read_number("-1,234")
    assert n is not None and n.by_mark == {".": -1234, ",": -1.234}


def test_slash_order() -> None:
    got = [slash_order(t) for t in ("20/11/2026", "11/20/2026", "05/11/2026", "05/05/2026")]
    assert got == ["dmy", "mdy", "unclear", None]
    assert slash_order("05-11-2026") is None  # the template's own format: day first


# ---- whole files ---------------------------------------------------------------------------------


def _sheets(date: Callable[..., str], number: Callable[[float], str]) -> list[Sheet]:
    """mini_clean.xlsx with every date and measured number typed the way one country types it."""
    sheets, _ = read_workbook((BROKEN / "mini_clean.xlsx").read_bytes())
    for s in sheets:
        nums = {i for i, h in enumerate(s.headers) if h in ("Force_kN", "Qty", "Strokes")}

        def cell(i: int, v: Any, nums: set[int] = nums) -> Any:
            if i in nums and isinstance(v, int | float):
                return number(v)
            m = DATE.match(v) if isinstance(v, str) else None
            return date(*m.groups()) if m else v

        s.rows = [(row, [cell(i, v) for i, v in enumerate(values)]) for row, values in s.rows]
    return sheets


def _group(n: float, thousands: str, decimal: str) -> str:
    return f"{n:,.10g}".translate(str.maketrans(",.", thousands + decimal))


def _us_date(d: str, m: str, y: str, hh: str | None, mm: str | None, ss: str | None) -> str:
    if hh is None:
        return f"{int(m)}/{int(d)}/{y}"
    h = int(hh)
    return f"{int(m)}/{int(d)}/{y} {h % 12 or 12}:{mm}{ss or ''} {'PM' if h >= 12 else 'AM'}"


def _with(sep: str) -> Callable[..., str]:
    def date(d: str, m: str, y: str, hh: str | None, mm: str | None, ss: str | None) -> str:
        return f"{d}{sep}{m}{sep}{y}" + (f" {hh}:{mm}{ss or ''}" if hh else "")

    return date


def _indian(n: float) -> str:
    whole, _, rest = f"{n:.10g}".partition(".")
    head, tail = whole[:-3], whole[-3:]
    head = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", head)
    return (f"{head},{tail}" if head else tail) + (f".{rest}" if rest else "")


def _iso(d: str, m: str, y: str, hh: str | None, mm: str | None, ss: str | None) -> str:
    return f"{y}-{m}-{d}" + (f"T{hh}:{mm}{ss or ':00'}+05:30" if hh else "")


@pytest.mark.parametrize(
    ("date", "number"),
    [
        (_us_date, lambda n: _group(n, ",", ".")),
        (_with("."), lambda n: _group(n, ".", ",")),
        (_with("/"), _indian),
        (_iso, lambda n: _group(n, " ", ",")),
    ],
    ids=["US", "German", "Indian", "ISO"],
)
def test_every_country_loads_the_same_values(
    date: Callable[..., str], number: Callable[[float], str]
) -> None:
    plain, _ = read_workbook((BROKEN / "mini_clean.xlsx").read_bytes())
    want = check(plain, [], now=NOW, time_zone="Asia/Kolkata")
    got = check(_sheets(date, number), [], now=NOW, time_zone="Asia/Kolkata")
    assert (want.status, got.status, got.questions) == ("ready", "ready", [])
    assert got.records == want.records


def _file(dates: list[str], forces: list[Any] | None = None) -> list[Sheet]:
    head = ["SerialNo", "Station", "Force_kN", "TS"]
    forces = forces or [300.0] * len(dates)
    rows = [
        (i + 2, [f"BRK220-L3-{i:07d}", "ST10", f, d])
        for i, (d, f) in enumerate(zip(dates, forces, strict=True))
    ]
    return [Sheet("PressLog", 1, head, rows)]


def _check(sheets: list[Sheet], **read_as: str) -> Report:
    return check(sheets, [], now=NOW, time_zone="Asia/Kolkata", read_as=read_as)


def _days(r: Report) -> list[tuple[int, int]]:
    return [(p["ts"].day, p["ts"].month) for p in r.records["process_parameters"]]


def test_unclear_date_follows_the_file() -> None:
    day_first = _check(_file(["05/11/2026 10:00", "20/11/2026 10:00"]))
    month_first = _check(_file(["05/11/2026 10:00", "11/20/2026 10:00"]))
    assert (_days(day_first), _days(month_first)) == ([(5, 11), (20, 11)], [(11, 5), (20, 11)])
    for r in (day_first, month_first):
        assert r.status == "ready" and r.warnings == 0
        assert [i.code for i in r.issues] == ["date_order_used"]


def test_unclear_date_is_asked_and_never_ready_unanswered() -> None:
    sheets = _file(["05/11/2026 10:00", "06/11/2026 10:00"])
    r = _check(sheets)
    assert r.status == "needs_answer" and r.records["process_parameters"] == []
    assert r.questions == [
        {
            "key": "date_order",
            "count": 2,
            "sheet": "PressLog",
            "row": 2,
            "column": "TS",
            "value": "05/11/2026 10:00",
            "options": [
                {"value": "dmy", "reads_as": "5 November 2026"},
                {"value": "mdy", "reads_as": "11 May 2026"},
            ],
        }
    ]
    assert _days(_check(sheets, date_order="dmy")) == [(5, 11), (6, 11)]
    assert _days(_check(sheets, date_order="mdy")) == [(11, 5), (11, 6)]


def test_dashes_elsewhere_do_not_settle_a_slash_date() -> None:
    assert _check(_file(["20-11-2026 10:00", "05/11/2026 10:00"])).status == "needs_answer"


def test_mixed_date_orders_stop_the_unclear_rows() -> None:
    r = _check(_file(["20/11/2026 10:00", "11/20/2026 10:00", "05/11/2026 10:00"]))
    assert r.status == "has_errors" and r.questions == []
    assert [(i.level, i.code, i.row) for i in r.issues] == [
        ("warning", "date_order", 3),
        ("error", "date_ambiguous", 4),
    ]


def test_unclear_number_is_asked_follows_the_file_or_stops() -> None:
    d = "20-11-2026 10:00"

    def values(r: Report) -> list[float]:
        return [p["value"] for p in r.records["process_parameters"]]

    alone = _file([d], ["1,234"])
    asked = _check(alone)
    assert asked.status == "needs_answer" and asked.questions[0]["key"] == "decimal"
    assert [o["reads_as"] for o in asked.questions[0]["options"]] == ["1234", "1.234"]
    assert values(_check(alone, decimal=".")) == [1234]
    assert values(_check(alone, decimal=",")) == [1.234]
    assert values(_check(_file([d, d], ["1,234", "300.5"]))) == [1234, 300.5]
    assert values(_check(_file([d, d], ["1,234", "300,5"]))) == [1.234, 300.5]
    mixed = _check(_file([d, d, d], ["1,234", "300,5", "300.5"]))
    assert mixed.status == "has_errors"
    assert [(i.code, i.row) for i in mixed.issues if i.level == "error"] == [
        ("number_ambiguous", 2)
    ]
