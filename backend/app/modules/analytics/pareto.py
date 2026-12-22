"""Defect Pareto and trends (pure calculation, no database). Plan: docs/plans/defect-pareto.md.

Input is already one count per part: the read keeps one result per part, check and time, the
newest load winning, so a file loaded twice counts once. Here we only order, share and judge:

- Pareto: defects worst first, each with its share and the running share. Rejects with no
  defect code are a bar of their own (`None`), never dropped.
- Rate: rejected parts per 1,000 parts checked in the same weeks, so a busy week doesn't look
  worse just for making more parts.
- Rising: in the newest week, a defect's rate is at least twice the pooled rate of the earlier
  weeks and at least 5 parts above what that rate predicts, with at least two earlier weeks."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

RISE_RATIO = 2.0  # the newest week's rate against the earlier weeks' pooled rate
RISE_PARTS = 5  # parts above what the earlier rate predicts: fewer is noise
RISE_WEEKS = 2  # earlier weeks needed before "rising" is judged
HEAD_SHARE = 80.0  # "N defects make 80% of rejects"
PER = 1000  # rates are per 1,000 parts checked

Code = str | None  # None: rejected with no defect code


@dataclass(frozen=True, slots=True)
class Reject:
    week: str  # ISO week in the plant's time zone, "2026-W47"
    defect: Code
    parts: int


@dataclass(frozen=True, slots=True)
class Bar:
    defect: Code
    parts: int
    share: float  # percent of all rejects, one decimal
    running: float  # running share, worst first
    rate: float | None  # per 1,000 checked; None when nothing was checked
    rising: bool


@dataclass(frozen=True, slots=True)
class WeekPoint:
    week: str
    parts: int
    checked: int
    rate: float | None


@dataclass(frozen=True, slots=True)
class Rising:
    judged: bool  # False: fewer than RISE_WEEKS earlier weeks
    week: str | None  # the newest week, judged against the ones before
    defects: frozenset[Code]


def _rate(parts: int, checked: int) -> float | None:
    return round(PER * parts / checked, 2) if checked else None


def _key(code: Code) -> tuple[int, str]:
    return (1, "") if code is None else (0, code)  # no-code last among equal counts


def rising(rejects: Iterable[Reject], checked: Mapping[str, int]) -> Rising:
    """Which defects rose in the newest week that has parts checked."""
    weeks = sorted(w for w, n in checked.items() if n > 0)
    if not weeks:
        return Rising(False, None, frozenset())
    last, before = weeks[-1], weeks[:-1]
    if len(before) < RISE_WEEKS:
        return Rising(False, last, frozenset())
    checked_before = sum(checked[w] for w in before)
    now: dict[Code, int] = {}
    earlier: dict[Code, int] = {}
    for r in rejects:
        if r.week == last:
            now[r.defect] = now.get(r.defect, 0) + r.parts
        elif r.week in before:
            earlier[r.defect] = earlier.get(r.defect, 0) + r.parts
    out = set()
    for code, n in now.items():
        rate = earlier.get(code, 0) / checked_before
        expected = rate * checked[last]
        if n >= expected + RISE_PARTS and n >= RISE_RATIO * expected:
            out.add(code)
    return Rising(True, last, frozenset(out))


def pareto(rejects: Iterable[Reject], checked: Mapping[str, int]) -> list[Bar]:
    """Defects worst first, with shares, rates over all the weeks given, and the rising mark."""
    rows = list(rejects)
    counts: dict[Code, int] = {}
    for r in rows:
        if r.parts:
            counts[r.defect] = counts.get(r.defect, 0) + r.parts
    total = sum(counts.values())
    all_checked = sum(checked.values())
    up = rising(rows, checked).defects
    bars, run = [], 0
    for code in sorted(counts, key=lambda c: (-counts[c], _key(c))):
        run += counts[code]
        bars.append(
            Bar(
                defect=code,
                parts=counts[code],
                share=round(100 * counts[code] / total, 1),
                running=round(100 * run / total, 1),
                rate=_rate(counts[code], all_checked),
                rising=code in up,
            )
        )
    return bars


def head(bars: list[Bar]) -> int:
    """How many of the worst defects make HEAD_SHARE of the rejects (0 when there are none)."""
    for i, b in enumerate(bars, 1):
        if b.running >= HEAD_SHARE:
            return i
    return len(bars)


def trend(rejects: Iterable[Reject], checked: Mapping[str, int], defect: Code) -> list[WeekPoint]:
    """One defect week by week, every week with parts checked, zero weeks included."""
    parts: dict[str, int] = {}
    for r in rejects:
        if r.defect == defect:
            parts[r.week] = parts.get(r.week, 0) + r.parts
    return [
        WeekPoint(w, parts.get(w, 0), checked[w], _rate(parts.get(w, 0), checked[w]))
        for w in sorted(checked)
        if checked[w] > 0
    ]


def says(bars: list[Bar]) -> str:
    """The list page's sentence."""
    if not bars:
        return "No rejected parts in this period."
    n = head(bars)
    first = "1 defect makes" if n == 1 else f"{n} defects make"
    return f"{first} {bars[n - 1].running:.0f}% of rejected parts."
