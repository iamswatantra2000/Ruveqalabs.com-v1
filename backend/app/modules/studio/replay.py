"""Runs past parts through a process, step by step, as the station would have. Pure: no database.

What it can know: the readings that were recorded, the limits, the counters, the holds. What it
can't know is never guessed quietly: it is counted in `Run.unknown`, and Compare then never says
"same" without saying what is left to check. In short:

- A counter (a value a formula changes) keeps its number from part to part, starting at zero.
- A check that passes follows "pass" (or its one plain link). If it fails with no "fail" link, the
  part stops there.
- Work by people is left out: a second try goes the way of "tries used up".
- A hold whose condition is true stops the station. If a release step follows, someone releases it
  and the next part comes. If none does, no later part is made.
- Coming back to the first step means the next part.
"""

import re
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import datetime

from app.modules.studio.graph import Station, Step, assignment

Reading = float | str | None


@dataclass(frozen=True, slots=True)
class Part:
    serial: str
    at: datetime
    values: dict[str, Reading]


@dataclass(frozen=True, slots=True)
class Result:
    passed: bool
    told: tuple[str, ...]  # what the MES and the machines were asked to do, in order
    checks: dict[str, bool]  # each check that could be decided
    steps: frozenset[str]


@dataclass(slots=True)
class Run:
    results: list[Result] = field(default_factory=list)  # one per part made, in order
    holds: list[int] = field(default_factory=list)  # the parts that made the station hold
    stopped: int | None = None  # the part after which it never started again
    stop_step: str | None = None
    unknown: Counter[tuple[str, str]] = field(default_factory=Counter)  # (step, why) -> parts


OPS: dict[str, Callable[[float, float], bool]] = {
    ">=": lambda a, b: a >= b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    "<": lambda a, b: a < b,
    "==": lambda a, b: a == b,
}
_WHEN = re.compile(r"\s*([A-Za-z_]\w*)\s*(>=|<=|==|>|<)\s*(-?\d+(?:\.\d+)?)\s*")
_STEP = re.compile(r"([A-Za-z_]\w*)\s*([+-])\s*(\d+(?:\.\d+)?)")


def _number(x: Reading) -> float | None:
    try:
        return float(x) if x is not None else None
    except ValueError:
        return None


def _formula(text: str, now: dict[str, Reading]) -> tuple[str, Reading] | None:
    """The value and its new number, None for one that can't be worked out."""
    did = assignment(text)
    if did is None:
        return None
    (name, _), right = did
    if (plain := _number(right)) is not None:
        return name, plain
    m = _STEP.fullmatch(right)
    base = _number(now.get(m[1])) if m else None
    if m is None or base is None:
        return name, None
    return name, base + float(m[3]) * (1 if m[2] == "+" else -1)


class _Walk:
    def __init__(self, station: Station, holds: bool) -> None:
        self.st, self.holds = station, holds
        self.steps = {s.id: s for s in station.steps}
        self.start = station.steps[0].id
        self.links = {s.id: [k for k in station.links if k.source == s.id] for s in station.steps}
        self.counters: dict[str, Reading] = {
            did[0][0]: 0.0
            for s in station.steps
            for k in ("on_pass", "on_fail")
            if k in s.settings and (did := assignment(s.settings[k]))
        }
        self.counters |= {
            s.settings["resets"]: 0.0 for s in station.steps if "resets" in s.settings
        }
        self.run = Run()

    def _next(self, s: Step, passed: bool | None, seen: set[str]) -> str | None:
        links = self.links[s.id]
        if passed is not None:
            named = [k for k in links if k.when == ("pass" if passed else "fail")]
            if not named and passed:
                named = [k for k in links if k.when not in ("pass", "fail")]
            links = named
        ahead = [k for k in links if k.target not in seen or k.target == self.start]
        ahead.sort(key=lambda k: k.when != "always")
        if len({k.target for k in ahead}) > 1:
            self.run.unknown[s.id, "way"] += 1
        return ahead[0].target if ahead else None

    def _check(self, s: Step, now: dict[str, Reading]) -> bool | None:
        a = s.settings
        got = now.get(a.get("value", ""))
        if got is None:
            return None
        if "equals" in a:
            return str(got).strip().lower() == a["equals"].strip().lower()
        x = _number(got)
        ends = [_number(a[k]) for k in ("min", "max") if k in a]
        if x is None or not ends or None in ends:
            return None
        low, high = _number(a.get("min")), _number(a.get("max"))
        return (low is None or x >= low) and (high is None or x <= high)

    def part(self, i: int, part: Part) -> bool:
        """One part through the station. False: the station never starts again."""
        now: dict[str, Reading] = {**self.counters}
        seen: set[str] = set()
        told: list[str] = []
        checks: dict[str, bool] = {}
        passed, held = True, False
        at: str | None = self.start
        stop: str | None = None
        while at is not None and at not in seen:
            s = self.steps[at]
            seen.add(at)
            verdict: bool | None = None
            a = s.settings
            if "sets" in a:
                now[a["sets"]] = part.values.get(a["sets"])
            match s.kind:
                case "check":
                    verdict = self._check(s, now)
                    if verdict is None:
                        self.run.unknown[s.id, "check"] += 1
                        verdict = True
                    else:
                        checks[s.id] = verdict
                    passed = passed and verdict
                    key = "on_pass" if verdict else "on_fail"
                    if key in a:
                        did = _formula(a[key], now)
                        if did is None or did[1] is None:
                            self.run.unknown[s.id, "formula"] += 1
                        if did is not None:
                            now[did[0]] = self.counters[did[0]] = did[1]
                case "send" | "machine":
                    told.append(f"{s.kind}:{a.get('service') or a.get('tag') or s.id}")
                case "hold" if self.holds:
                    held = self._holds(s, now)
                    if held:
                        self.run.holds.append(i)
                        stop = s.id
                case "release" if held:
                    held = False
                    if "resets" in a:
                        now[a["resets"]] = self.counters[a["resets"]] = 0.0
                case "scan" | "read" | "screen" | "hold" | "release":
                    pass
                case _:
                    self.run.unknown[s.id, "kind"] += 1
            at = self._next(s, verdict, seen)
            if at == self.start:
                break
        self.run.results.append(Result(passed, tuple(told), checks, frozenset(seen)))
        if held:
            self.run.stopped, self.run.stop_step = i, stop
        return not held

    def _holds(self, s: Step, now: dict[str, Reading]) -> bool:
        if "when" not in s.settings:
            return True
        m = _WHEN.fullmatch(s.settings["when"])
        x = _number(now.get(m[1])) if m else None
        if m is None or x is None:
            self.run.unknown[s.id, "hold"] += 1
            return False
        return OPS[m[2]](x, float(m[3]))


def replay(station: Station, parts: Sequence[Part], *, holds: bool = True) -> Run:
    """`holds=False`: as if the station never held, to see what the checks alone do."""
    walk = _Walk(station, holds)
    for i, p in enumerate(parts):
        if not walk.part(i, p):
            break
    return walk.run
