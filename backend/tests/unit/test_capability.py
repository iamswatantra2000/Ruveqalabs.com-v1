"""Process capability rules against an answer key written from planted settings, never from the
app's own output (docs/plans/process-capability.md, "Done when" 1 to 7)."""

import json
import random
from datetime import UTC, datetime, timedelta
from pathlib import Path
from statistics import fmean, stdev
from zoneinfo import ZoneInfo

import pytest

from app.modules.analytics.capability import by_week, measure, says
from app.modules.analytics.spc import GROUP, Group

KEY = json.loads(
    (Path(__file__).resolve().parents[3] / "evals/capability/answer_key.json").read_text()
)
START = datetime(2026, 11, 16, 0, 30, tzinfo=UTC)


def _groups(values: list[float], every: timedelta = timedelta(minutes=1)) -> list[Group]:
    out = []
    for i in range(0, len(values) - GROUP + 1, GROUP):
        chunk = values[i : i + GROUP]
        at = START + every * i
        out.append(Group(at, at + every * (GROUP - 1), fmean(chunk), stdev(chunk)))
    return out


def _normal(mean: float, sd: float, n: int, seed: int, drift: float = 0.0) -> list[float]:
    r = random.Random(seed)  # noqa: S311 - fake data
    return [r.gauss(mean + drift * i / n, sd) for i in range(n)]


def _outside(values: list[float], lsl: float | None, usl: float | None) -> int:
    return sum((lsl is not None and v < lsl) or (usl is not None and v > usl) for v in values)


@pytest.mark.parametrize("row", KEY["rows"], ids=lambda r: r["row"])
def test_demo_plant_matches_the_planted_key(row: dict) -> None:  # type: ignore[type-arg]
    """Values made the way the generator makes them (clipped one sd inside the limits), then
    measured. Every number lands within the key's tolerance."""
    lo, hi, sd = row["lsl"], row["usl"], row["sd"]
    if "drift" in row:  # T-42: starts low and rises, not clipped
        values = _normal(row["mean"] - row["drift"] / 2, sd, 1250, 47, drift=row["drift"])
    else:
        values = [min(max(v, lo + sd), hi - sd) for v in _normal(row["mean"], sd, 5000, 34)]
    c = measure(_groups(values), lo, hi)
    tol = KEY["tolerance"]
    assert c.cp == pytest.approx(row["cp"], abs=tol)
    assert c.cpk == pytest.approx(row["cpk"], abs=tol)
    assert c.ppk == pytest.approx(row["ppk"], abs=tol)
    if row["colour_checked"]:
        assert c.level == row["colour"]


def test_centred_and_tight_is_capable() -> None:
    c = measure(_groups(_normal(50, 1, 2500, 1)), 40, 60)  # true Cp = Cpk = 3.33
    assert c.cp == pytest.approx(3.33, abs=0.15) and c.cpk == pytest.approx(3.33, abs=0.15)
    assert (c.level, c.why) == ("good", "capable")
    assert says(c).startswith("Capable: ")


def test_off_centre_is_named_and_says_which_limit() -> None:
    """True Cp 1.67, Cpk 1.0: centring alone would fix it."""
    c = measure(_groups(_normal(54, 2, 2500, 2)), 40, 60)
    assert c.cpk == pytest.approx(1.0, abs=0.1)
    assert (c.level, c.why, c.near) == ("poor", "off_centre", "upper")
    assert "upper limit" in says(c) and "Centred, it would reach" in says(c)


def test_spread_too_wide_is_named() -> None:
    """Centred, but true Cp = Cpk = 0.83: centring can't help."""
    c = measure(_groups(_normal(50, 4, 2500, 3)), 40, 60)
    assert (c.level, c.why) == ("poor", "spread")
    assert "spread is too wide" in says(c)


def test_one_limit_gives_cpk_on_that_side_only() -> None:
    c = measure(_groups(_normal(50, 2, 2500, 4)), None, 60)  # true Cpk = 1.67
    assert c.cp is None and c.pp is None
    assert c.cpk == pytest.approx(1.67, abs=0.1)
    assert c.near == "upper"


def test_no_limits_and_wrong_way_round_say_so() -> None:
    g = _groups(_normal(50, 2, 500, 5))
    for lo, hi in ((None, None), (60, 40)):
        c = measure(g, lo, hi)
        assert c.cpk is None and c.why == "no_limits" and c.level == "unknown"
    assert "No limits" in says(measure(g, None, None))


def test_too_few_parts_gives_no_number() -> None:
    c = measure(_groups(_normal(50, 1, 60, 6)), 40, 60)  # 2 groups: 50 parts
    assert (c.cpk, c.why, c.parts) == (None, "too_few", 50)
    assert "at least 100" in says(c)


def test_tool_change_is_not_blurred() -> None:
    """Two tools measured apart keep their own numbers; blurred together the long-term number
    falls between them and says less than either."""
    t41 = _groups(_normal(181.5, 3.2, 2500, 7))
    t42 = _groups(_normal(193.7, 3.4, 1250, 8))
    a, b, both = measure(t41, 160, 195), measure(t42, 160, 195), measure(t41 + t42, 160, 195)
    assert a.level == "fair" and b.level == "poor"
    assert both.ppk is not None and both.ppk < a.ppk  # type: ignore[operator]
    assert both.sd_overall > both.sd_within  # type: ignore[operator]


def test_not_bell_shaped_says_read_with_care() -> None:
    """Most parts tight in the middle, a fat tail outside: far more parts outside the limits
    than the spread predicts."""
    r = random.Random(9)  # noqa: S311 - fake data
    values = [r.gauss(50, 1.5) for _ in range(2400)] + [r.choice((37.0, 63.0)) for _ in range(100)]
    r.shuffle(values)
    lo, hi = 40, 60
    c = measure(_groups(values), lo, hi, outside=_outside(values, lo, hi))
    assert c.care and "Read with care" in says(c)
    plain = _normal(50, 2, 2500, 10)
    assert not measure(_groups(plain), lo, hi, outside=_outside(plain, lo, hi)).care


def test_weekly_trend_follows_plant_weeks_and_skips_thin_weeks() -> None:
    """Two weeks of parts (worse in the second), then a thin third week."""
    every = timedelta(minutes=10)
    values = _normal(50, 1, 1000, 11) + _normal(55, 1, 1000, 12) + _normal(50, 1, 75, 13)
    points = by_week(_groups(values, every), 40, 60, ZoneInfo("Asia/Kolkata"))
    assert [p.week for p in points] == ["2026-W47", "2026-W48"]
    assert points[0].cpk > points[1].cpk  # type: ignore[operator]
