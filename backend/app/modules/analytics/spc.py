"""Drift rules for one measurement at one station (pure calculation, no database).

Parts are averaged in groups of 25. The first 40 groups after a start say what is normal; then
each new average meets two tests: a jump (two averages in a row far from normal) and a creep (an
EWMA, a weighted average that remembers, moves away from normal). A shift must also be big enough
to matter next to the spread of single parts: with thousands of measured parts, a tiny shift is
easy to prove and means nothing on the floor."""

from collections.abc import Collection, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from math import sqrt
from statistics import fmean, stdev
from typing import Literal

GROUP = 25  # parts in one average
LEARN = 40  # averages that say what is normal: 1,000 parts
WEIGHT = 0.2  # EWMA: how much the newest average counts
JUMP, CREEP = 4.0, 4.0  # how many standard deviations away is far
MATTERS = {"jump": 1.0, "creep": 0.5}  # and at least this much of a single part's spread
IN_A_ROW = 2

Kind = Literal["jump", "creep"]


@dataclass(frozen=True, slots=True)
class Group:
    """One average. `segment` goes up by one at every tool change or other fresh start."""

    first_at: datetime
    last_at: datetime
    mean: float
    sd: float  # of the single parts in it
    segment: int = 0


@dataclass(frozen=True, slots=True)
class Normal:
    mean: float
    sd: float  # of the averages
    part_sd: float  # of single parts
    carry: float = 0.0  # 0 to 1: how much one average is like the one before it


@dataclass(frozen=True, slots=True)
class Drift:
    kind: Kind
    started_at: datetime  # when the values began to move, as well as the averages can tell
    found_at: datetime  # the part that made it certain
    last_at: datetime  # the newest part looked at in this stretch
    normal: float
    now: float  # the newest average looked at, smoothed
    after_change: bool  # seen while learning the new normal after a fresh start
    segment: int  # where it was last seen
    settled: bool  # the level it ended at is already the new normal

    @property
    def up(self) -> bool:
        return self.now > self.normal


@dataclass(frozen=True, slots=True)
class Reading:
    drifts: list[Drift]
    normal: Normal | None  # None: too few parts since the last fresh start


def learn(groups: Sequence[Group]) -> Normal | None:
    if len(groups) < LEARN:
        return None
    first = groups[:LEARN]
    means = [g.mean for g in first]
    part_sd = sqrt(fmean(g.sd**2 for g in first))
    # The spread seen between averages, but never less than chance alone gives.
    sd = max(stdev(means), part_sd / sqrt(GROUP))
    return Normal(fmean(means), sd, part_sd, _carry(means))


def _carry(means: Sequence[float]) -> float:
    """Lag-1 autocorrelation. Machines wander a little with heat and material, and an average that
    remembers would take that wander for a creep."""
    mid = fmean(means)
    total = sum((x - mid) ** 2 for x in means)
    if not total:
        return 0.0
    pairs = zip(means, means[1:], strict=False)
    return min(max(sum((x - mid) * (y - mid) for x, y in pairs) / total, 0.0), 0.95)


def read(groups: Sequence[Group], forget: Collection[int] = ()) -> Reading:
    """Every drift in these averages (oldest first). One that goes on is the same drift, not a new
    one, also when a tool change didn't stop it. `forget`: segments that an engineer started by
    accepting the values, so they aren't compared with what came before."""
    drifts: list[Drift] = []
    before: Normal | None = None
    normal: Normal | None = None
    on: Drift | None = None  # the last drift, while nothing has shown that it stopped

    def add(d: Drift | None) -> None:
        nonlocal on
        if d is None:
            return
        if on and on.up == d.up and (d.after_change or on.kind == "creep"):
            drifts[-1] = replace(
                on, last_at=d.last_at, now=d.now, segment=d.segment, settled=d.settled
            )
        else:
            drifts.append(d)
        on = drifts[-1]

    for segment in sorted({g.segment for g in groups}):
        mine = [g for g in groups if g.segment == segment]
        normal = learn(mine)
        if segment in forget:
            before, on = None, None
        if before:
            moved = _watch(mine[:LEARN], before, after_change=True)
            if moved is None:
                on = None  # back to normal
            add(moved)
        if normal:
            add(_watch(mine[LEARN:], normal, after_change=False))
        before = normal or before
    return Reading(drifts, normal)


def _watch(groups: Sequence[Group], normal: Normal, *, after_change: bool) -> Drift | None:
    far = max(JUMP * normal.sd, MATTERS["jump"] * normal.part_sd)
    kept = normal.carry * (1 - WEIGHT)
    smooth_sd = normal.sd * sqrt(WEIGHT / (2 - WEIGHT) * (1 + kept) / (1 - kept))
    away = max(CREEP * smooth_sd, MATTERS["creep"] * normal.part_sd)
    found: Drift | None = None
    smooth, run, side = normal.mean, 0, 0
    run_from = start = groups[0].first_at if groups else None
    for g in groups:
        off = g.mean - normal.mean
        now_side = 0 if abs(off) <= far else (1 if off > 0 else -1)
        run = run + 1 if now_side and now_side == side else (1 if now_side else 0)
        if run == 1:
            run_from = g.first_at
        side = now_side
        was = smooth - normal.mean
        # One odd average counts as far, no further: a few bad readings are not a creep.
        held = normal.mean + max(-far, min(far, off)) if found is None else g.mean
        smooth = WEIGHT * held + (1 - WEIGHT) * smooth
        if was * (smooth - normal.mean) <= 0:  # crossed normal: a move began here at the earliest
            start = g.first_at
        if found is None:
            assert run_from and start
            if run >= IN_A_ROW:
                found = Drift("jump", run_from, g.last_at, g.last_at, normal.mean, g.mean,
                              after_change, g.segment, after_change)  # fmt: skip
            elif abs(smooth - normal.mean) > away:
                found = Drift("creep", start, g.last_at, g.last_at, normal.mean, smooth,
                              after_change, g.segment, after_change)  # fmt: skip
    return replace(found, now=smooth, last_at=groups[-1].last_at) if found else None
