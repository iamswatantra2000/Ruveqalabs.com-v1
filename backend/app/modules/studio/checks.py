"""Problems in a process, found by code (no AI). Pure functions on the graph.

Each rule names something that can surprise a plant, says why, and points at its steps. A clean
process gives an empty list; the answer key is database/seeds/demo_mes/answer_key.json.
"""

from collections.abc import Iterable
from dataclasses import dataclass

from app.modules.studio.graph import Station, Step
from app.modules.studio.words import label


@dataclass(frozen=True, slots=True)
class Finding:
    kind: str
    step_id: str  # where to look first
    value: str | None
    title: str
    body: str
    steps: tuple[str, ...]  # every step it is about


def _after(station: Station, starts: Iterable[str], *, back: bool = False) -> set[str]:
    """The steps that can be reached from these (or, `back`, that can reach them), themselves
    included."""
    seen, todo = set(), list(starts)
    while todo:
        x = todo.pop()
        if x in seen:
            continue
        seen.add(x)
        todo += [k.source for k in station.links if k.target == x] if back else [
            k.target for k in station.links if k.source == x
        ]  # fmt: skip
    return seen


def _limits(s: Step) -> Finding | None:
    low, high = s.settings.get("min"), s.settings.get("max")
    if s.kind != "check" or (low is None) == (high is None):
        return None
    value = s.settings.get("value")
    has, missing, no = (
        ("a lower", "high", "upper") if high is None else ("an upper", "low", "lower")
    )
    return Finding(
        "one_limit", s.id, value, f"Nothing stops a value that is too {missing}",
        f"{s.title} has {has} limit of {low or high}, but no {no} one.", (s.id,),
    )  # fmt: skip


def find(station: Station) -> list[Finding]:
    out: list[Finding] = []
    start = station.steps[0].id
    reached = _after(station, [start])
    ends = [s.id for s in station.steps if not any(k.source == s.id for k in station.links)]
    can_end = _after(station, ends, back=True)
    releases = {s.id for s in station.steps if s.kind == "release"}

    for s in station.steps:
        if s.id not in reached:
            out.append(Finding(
                "not_reached", s.id, None, f"Nothing leads to {s.title}",
                "No step goes to it, so it never runs.", (s.id,),
            ))  # fmt: skip
        elif s.id not in can_end:
            out.append(Finding(
                "no_way_out", s.id, None, f"{s.title} can go round for ever",
                "From here every path comes back, and none of them ends.", (s.id,),
            ))  # fmt: skip
        if (f := _limits(s)) is not None:
            out.append(f)
        if s.kind == "hold" and not releases & _after(station, [s.id]):
            out.append(Finding(
                "never_released", s.id, None, "The hold is never released",
                "No step starts the station again. Someone has to do it outside this process.",
                (s.id,),
            ))  # fmt: skip

    for v in station.values:
        by = {
            how: [s for s in station.steps if (v.name, how) in s.writes]
            for how in ("set", "add", "back")
        }
        readers = [s for s in station.steps if v.name in s.reads]
        if by["add"] and not by["back"] and not by["set"]:
            s = by["add"][0]
            out.append(Finding(
                "never_back", s.id, v.name, f"The {label(v.name).lower()} never goes back to zero",
                f"{s.title} adds to it and no step sets it back. So one from the morning and one "
                "from the evening still add up.",
                tuple(dict.fromkeys(x.id for x in [*by["add"], *readers])),
            ))  # fmt: skip
        elif readers and not any(by.values()):
            s = readers[0]
            out.append(Finding(
                "never_set", s.id, v.name, f"The {label(v.name).lower()} is used but never set",
                f"{s.title} uses it, and no step in this process gives it a value.",
                tuple(x.id for x in readers),
            ))  # fmt: skip
    order = {s.id: i for i, s in enumerate(station.steps)}
    return sorted(out, key=lambda f: (order[f.step_id], f.kind))
