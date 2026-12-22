"""Process capability for one measurement (pure calculation, no database).

Takes the same groups of 25 parts that the drift rules use (`spc.Group`), so a tool change
starts a new row and is never blurred into one number. Formulas as in the AIAG SPC manual:

- short-term spread (within groups, pooled): Cp = (USL - LSL) / 6s, Cpk = nearest limit / 3s
- long-term spread (all parts): Pp and Ppk, the same with the overall standard deviation

The overall spread is worked out exactly from the groups (within plus between), so no single
values are needed. Colours follow the usual automotive targets: 1.67 and 1.33."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import tzinfo
from math import erf, sqrt
from statistics import fmean
from typing import Literal

from app.modules.analytics.spc import GROUP, Group

GOOD, FAIR = 1.67, 1.33  # Cpk at or above GOOD is green, at or above FAIR amber, below red
MIN_PARTS = 100  # fewer and a capability number can't be trusted
WEEK_MIN_GROUPS = 4  # a week needs 100 parts to get its own point
# "Read with care": found outside the limits against what a bell curve with this spread predicts
CARE_MIN_PARTS, CARE_RATIO = 5, 3.0

Level = Literal["good", "fair", "poor", "unknown"]
Why = Literal["capable", "spread", "off_centre", "too_few", "no_limits"]


@dataclass(frozen=True, slots=True)
class Capability:
    parts: int
    mean: float | None
    sd_within: float | None
    sd_overall: float | None
    cp: float | None  # needs both limits
    cpk: float | None  # one limit gives Cpk on that side only
    pp: float | None
    ppk: float | None
    level: Level
    why: Why
    near: Literal["upper", "lower"] | None  # the limit the process runs closer to
    care: bool  # values don't look bell-shaped: read with care


_RANK = {"poor": 0, "fair": 1, "good": 2}


def _level(x: float) -> Literal["good", "fair", "poor"]:
    return "good" if x >= GOOD else "fair" if x >= FAIR else "poor"


def _round(x: float | None) -> float | None:
    return None if x is None else round(x, 2)


def _indices(
    mean: float, sd: float, lsl: float | None, usl: float | None
) -> tuple[float | None, float | None]:
    """(C or P, C or P with k) for one spread."""
    if sd <= 0:
        return None, None
    both = (usl - lsl) / (6 * sd) if lsl is not None and usl is not None else None
    sides = [
        x
        for x in (
            (usl - mean) if usl is not None else None,
            (mean - lsl) if lsl is not None else None,
        )
        if x is not None
    ]
    return both, (min(sides) / (3 * sd) if sides else None)


def _phi(z: float) -> float:
    return 0.5 * (1 + erf(z / sqrt(2)))


def _outside_share(mean: float, sd: float, lsl: float | None, usl: float | None) -> float:
    low = _phi((lsl - mean) / sd) if lsl is not None else 0.0
    high = 1 - _phi((usl - mean) / sd) if usl is not None else 0.0
    return low + high


def measure(
    groups: Sequence[Group],
    lsl: float | None,
    usl: float | None,
    outside: int | None = None,
) -> Capability:
    """Capability of one row. `outside` is the number of single parts found outside the limits,
    when known; it only feeds the "read with care" check."""
    parts = len(groups) * GROUP
    if lsl is not None and usl is not None and lsl >= usl:
        lsl = usl = None  # limits the wrong way round are no limits
    if lsl is None and usl is None:
        return Capability(
            parts, None, None, None, None, None, None, None, "unknown", "no_limits", None, False
        )
    if parts < MIN_PARTS:
        return Capability(
            parts, None, None, None, None, None, None, None, "unknown", "too_few", None, False
        )

    mean = fmean(g.mean for g in groups)
    within_ss = sum((GROUP - 1) * g.sd**2 for g in groups)
    between_ss = sum(GROUP * (g.mean - mean) ** 2 for g in groups)
    sd_within = sqrt(within_ss / (len(groups) * (GROUP - 1)))
    sd_overall = sqrt((within_ss + between_ss) / (parts - 1))
    cp, cpk = _indices(mean, sd_within, lsl, usl)
    pp, ppk = _indices(mean, sd_overall, lsl, usl)

    near: Literal["upper", "lower"] | None = None
    if lsl is not None and usl is not None:
        near = "upper" if usl - mean < mean - lsl else "lower"
    elif usl is not None:
        near = "upper"
    elif lsl is not None:
        near = "lower"

    level: Level = "unknown"
    why: Why = "capable"
    if cpk is not None:
        # The colour follows the number on the screen: 1.668 shows as 1.67, so it is green.
        level = _level(round(cpk, 2))
        if level != "good":
            # Would centring alone lift the colour? Then the trouble is the centre, not the spread.
            lifted = cp is not None and _RANK[_level(round(cp, 2))] > _RANK[level]
            why = "off_centre" if lifted else "spread"

    care = False
    if outside is not None and sd_overall > 0:
        expected = _outside_share(mean, sd_overall, lsl, usl) * parts
        care = (outside >= CARE_MIN_PARTS and outside > CARE_RATIO * expected) or (
            expected >= CARE_MIN_PARTS and outside < expected / CARE_RATIO
        )
    return Capability(
        parts,
        round(mean, 4),
        round(sd_within, 4),
        round(sd_overall, 4),
        _round(cp),
        _round(cpk),
        _round(pp),
        _round(ppk),
        level,
        why,
        near,
        care,
    )


def says(c: Capability, unit: str = "") -> str:
    """The one plain sentence under the colour."""
    u = f" {unit}" if unit else ""
    if c.why == "no_limits":
        return (
            "No limits in the plant file for this measurement, so capability can't be worked out."
        )
    if c.why == "too_few":
        return f"Only {c.parts} parts measured; capability needs at least {MIN_PARTS}."
    side = {"upper": "upper", "lower": "lower"}.get(c.near or "", "")
    if c.level == "good":
        text = "Capable: the parts sit well inside the limits."
    elif c.why == "off_centre":
        text = (
            f"Not capable: the process runs off centre, close to the {side} limit."
            if c.level == "poor"
            else f"Capable, but below the {GOOD} target: it runs closer to the {side} limit."
        )
        text += f" Centred, it would reach {c.cp:.2f}."
    else:
        text = (
            "Not capable: the spread is too wide for the limits."
            if c.level == "poor"
            else f"Capable, but below the {GOOD} target: the spread is close to the limits."
        )
    if c.mean is not None and c.level != "good" and c.near:
        text += f" Average {c.mean:.4g}{u}."
    if c.care:
        text += " Read with care: the values don't follow a bell curve, so the number may mislead."
    return text


@dataclass(frozen=True, slots=True)
class WeekPoint:
    week: str  # ISO week, e.g. 2026-W47
    parts: int
    cpk: float | None
    ppk: float | None


def by_week(
    groups: Sequence[Group], lsl: float | None, usl: float | None, tz: tzinfo
) -> list[WeekPoint]:
    """One point per plant-local ISO week; weeks with under 100 parts are left out."""
    weeks: dict[str, list[Group]] = {}
    for g in groups:
        y, w, _ = g.first_at.astimezone(tz).isocalendar()
        weeks.setdefault(f"{y}-W{w:02d}", []).append(g)
    out = []
    for week, gs in sorted(weeks.items()):
        if len(gs) < WEEK_MIN_GROUPS:
            continue
        c = measure(gs, lsl, usl)
        out.append(WeekPoint(week, c.parts, c.cpk, c.ppk))
    return out
