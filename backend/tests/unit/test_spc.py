"""The drift rules on made-up averages: quiet stays quiet, creeps and jumps are found early."""

import random
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from statistics import fmean, stdev

import pytest

from app.modules.analytics.service import GROUP, LEARN, Group, read

T0 = datetime(2026, 12, 1, tzinfo=UTC)
USUAL, SPREAD = 180.0, 3.0


def _groups(
    seed: int, n: int = 200, off: Callable[[int], float] = lambda g: 0.0, segment: int = 0
) -> list[Group]:
    rnd = random.Random(seed)  # noqa: S311 - made-up values
    out = []
    for g in range(n):
        values = [rnd.gauss(USUAL, SPREAD) + off(g) for _ in range(GROUP)]
        at = T0 + timedelta(hours=g + segment * 1000)
        out.append(Group(at, at + timedelta(minutes=50), fmean(values), stdev(values), segment))
    return out


def _hour(at: datetime) -> float:
    return (at - T0) / timedelta(hours=1)


def test_quiet_measurements_give_no_warning() -> None:
    noisy = [seed for seed in range(40) if read(_groups(seed, 400)).drifts]
    assert noisy == []


@pytest.mark.parametrize("seed", range(5))
def test_a_creep_is_found_and_dated(seed: int) -> None:
    (d,) = read(_groups(seed, off=lambda g: max(0, g - 100) * 0.1)).drifts
    assert d.kind == "creep" and d.up
    assert 100 < _hour(d.found_at) < 145  # at most 4.5 of 15 to the limit
    assert 85 <= _hour(d.started_at) <= 125
    assert d.last_at == _groups(seed)[-1].last_at


@pytest.mark.parametrize("seed", range(5))
def test_a_jump_is_found_in_two_averages(seed: int) -> None:
    (d,) = read(_groups(seed, off=lambda g: -12.0 if g >= 120 else 0.0)).drifts
    assert (d.kind, d.up, _hour(d.started_at)) == ("jump", False, 120)
    assert _hour(d.found_at) < 122


def test_one_odd_average_is_not_a_drift() -> None:
    assert read(_groups(1, off=lambda g: 40.0 if g == 90 else 0.0)).drifts == []


def test_too_few_parts_say_nothing() -> None:
    r = read(_groups(1, LEARN - 1, off=lambda g: g * 3.0))
    assert r.normal is None and r.drifts == []
    assert read([]).drifts == []


def test_a_jump_at_a_tool_change_is_found_against_the_old_normal() -> None:
    groups = _groups(1) + _groups(2, off=lambda g: 14.0, segment=1)
    r = read(groups)
    (d,) = r.drifts
    assert (d.kind, d.after_change, d.segment) == ("jump", True, 1)
    assert r.normal and abs(r.normal.mean - USUAL - 14) < 1  # and the new level is the new normal
    assert read(groups, forget={1}).drifts == []  # an engineer accepted these values


def test_a_creep_that_a_tool_change_does_not_stop_stays_one_drift() -> None:
    def worn(g: int) -> float:
        return max(0, g - 100) * 0.1

    groups = _groups(1, off=worn) + _groups(2, off=lambda g: worn(g + 200), segment=1)
    (d,) = read(groups).drifts
    assert (d.kind, d.segment, d.last_at) == ("creep", 1, groups[-1].last_at)

    mended = read(_groups(1, off=worn) + _groups(2, segment=1)).drifts  # the new tool did help
    assert [(d.kind, d.segment) for d in mended] == [("creep", 0)]


def test_values_that_never_vary_are_fine() -> None:
    flat = [Group(T0 + timedelta(hours=i), T0 + timedelta(hours=i), 5.0, 0.0) for i in range(60)]
    assert read(flat).drifts == []
