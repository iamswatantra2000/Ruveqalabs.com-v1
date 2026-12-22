"""What changed between two versions of a process, and what it does to past parts. Pure, no AI.

The words are written here so every sentence comes from something that was worked out. When the
replay can't show something, `to_check` says so and the verdict is never a plain "same".
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from typing import Literal

from app.modules.studio import words
from app.modules.studio.checks import find
from app.modules.studio.graph import Station, Step, assignment
from app.modules.studio.replay import Part, Run, replay

Verdict = Literal["stops", "different", "to_check", "same", "no_parts"]
Tone = Literal["stops", "parts", "people", "unknown", "none"]
_FIRST: list[Tone] = ["stops", "parts", "people", "unknown", "none"]


@dataclass(frozen=True, slots=True)
class Change:
    kind: str
    title: str
    before: str | None
    after: str | None
    step_id: str | None
    side: Literal["before", "after"]  # the version whose picture shows it
    setting: str | None = None  # the one setting it is about
    old_id: str | None = None  # the same step in the old version, when its name in the MES changed
    effect: str | None = None  # None: no past parts to work it out from
    tone: Tone = "none"
    parts: tuple[int, ...] = ()  # the parts whose result at this step differs


@dataclass(frozen=True, slots=True)
class Comparison:
    verdict: Verdict
    title: str
    changes: list[Change]
    to_check: list[str]
    why: str | None = None
    fix: list[str] = field(default_factory=list)
    before: Run | None = None
    after: Run | None = None
    different: list[int] = field(default_factory=list)  # parts that end another way
    free: tuple[Run, Run] | None = None  # both, as if the station never held


def count(n: int, one: str) -> str:
    return f"{n:,} {one}{'' if n == 1 else 's'}"


def _times(n: int) -> str:
    return {1: "once", 2: "twice"}.get(n, f"{n:,} times")


def _pairs(a: Station, b: Station) -> tuple[list[tuple[Step, Step]], list[Step], list[Step]]:
    """Steps in both (by id, else the same kind and title), only in a, only in b."""
    ids = {s.id: s for s in b.steps}
    both = [(s, ids[s.id]) for s in a.steps if s.id in ids]
    gone = [s for s in a.steps if s.id not in ids]
    new = [s for s in b.steps if s.id not in {x.id for x in a.steps}]
    for s in list(gone):
        twin = next((x for x in new if (x.kind, x.title) == (s.kind, s.title)), None)
        if twin:
            both.append((s, twin))
            gone.remove(s)
            new.remove(twin)
    return both, gone, new


_LIMITS = ("min", "max")
_SOURCE = ("tag", "query")
_WORDS = {
    "sets": "the value it sets",
    "text": "what the operator reads",
    "service": "the MES service",
    "value": "the value it checks",
    "equals": "what it must equal",
    "on_pass": "what a pass does",
    "on_fail": "what a fail does",
    "when": "when it holds",
    "message": "the message",
    "role": "who may release",
    "resets": "what it sets back",
    "tries": "the number of tries",
}


def _source(s: Step) -> str:
    if "query" in s.settings:
        return f"the query “{s.settings['query']}”"
    return f"“{s.settings['tag']}”" if "tag" in s.settings else "nowhere"


def _put(setting: str, text: str | None) -> str | None:
    """A formula in plain words; anything else as it stands in the MES."""
    if text is None:
        return None
    if setting in ("on_pass", "on_fail") and (did := assignment(text)):
        said = words.does(*did[0])
        return said[0].upper() + said[1:]
    return words.when(text) if setting == "when" else text


def _step_changes(x: Step, y: Step) -> list[Change]:
    out = []
    a, b = x.settings, y.settings
    keys = {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}
    if x.kind != y.kind:
        out.append(
            Change("setting", f"{y.title} is another kind of step", x.kind, y.kind, y.id, "after")
        )
    if keys & set(_LIMITS):
        what = words.label(b.get("value") or a.get("value") or y.title)
        none = "no limits"
        out.append(
            Change(
                "limits",
                f"{what} limits moved",
                words.limits(x) or none,
                words.limits(y) or none,
                y.id,
                "after",
            )
        )
    if x.kind == y.kind == "read" and keys & set(_SOURCE):
        what = words.label(b.get("sets") or y.title)
        out.append(
            Change("source", f"{what} is read another way", _source(x), _source(y), y.id, "after")
        )
        keys -= set(_SOURCE)
    for k in sorted(keys - set(_LIMITS)):
        name = _WORDS.get(k, f"the setting “{k}”")
        kind = "text" if k in ("text", "message") else "setting"
        out.append(
            Change(
                kind, f"{y.title}: {name} changed", _put(k, a.get(k)), _put(k, b.get(k)), y.id,
                "after", setting=k,
            )
        )  # fmt: skip
    return [replace(c, old_id=x.id) for c in out]


def changes(a: Station, b: Station) -> list[Change]:
    both, gone, new = _pairs(a, b)
    out = [c for x, y in both for c in _step_changes(x, y)]
    out += [Change("added", f"New step: {s.title}", None, _says(b, s), s.id, "after") for s in new]
    out += [
        Change("removed", f"“{s.title}” was removed", _says(a, s), None, s.id, "before")
        for s in gone
    ]
    renamed = [(x, y) for x, y in both if x.title != y.title]
    if renamed:
        out.append(
            Change(
                "names",
                f"{renamed[0][1].title} has a new name"
                if len(renamed) == 1
                else f"{len(renamed)} steps have new names",
                ", ".join(x.title for x, _ in renamed),
                ", ".join(y.title for _, y in renamed),
                renamed[0][1].id,
                "after",
            )
        )
    # The way through, between steps that are in both. New and removed steps bring their own.
    names = {x.id: y.id for x, y in both}
    kept = set(names.values())
    was = {
        (names[k.source], names[k.target], k.when)
        for k in a.links
        if k.source in names and k.target in names
    }
    now = {(k.source, k.target, k.when) for k in b.links if k.source in kept and k.target in kept}
    title = {s.id: s.title for s in b.steps}
    for source in dict.fromkeys(s.id for s in b.steps):
        lost = sorted(t for t in was - now if t[0] == source)
        extra = sorted(t for t in now - was if t[0] == source)
        if lost or extra:
            out.append(
                Change(
                    "way",
                    f"The way on from {title[source]} changed",
                    _ways(lost, title),
                    _ways(extra, title),
                    source,
                    "after",
                )
            )
    used = {n for s in (*a.steps, *b.steps) for n in (*s.reads, *(w for w, _ in s.writes))}
    va, vb = {v.name: v.type for v in a.values}, {v.name: v.type for v in b.values}
    loose = sorted(
        n
        for n in va.keys() | vb.keys()
        if va.get(n) != vb.get(n) and (n not in used or (n in va and n in vb))
    )
    out += [
        Change(
            "value",
            f"The value {words.label(n).lower()} changed",
            va.get(n),
            vb.get(n),
            None,
            "after",
        )
        for n in loose
    ]
    if a.steps[0].id not in names or names[a.steps[0].id] != b.steps[0].id:
        out.append(
            Change(
                "way",
                "The process starts at another step",
                a.steps[0].title,
                b.steps[0].title,
                b.steps[0].id,
                "after",
            )
        )
    return out


def _ways(links: list[tuple[str, str, str]], title: dict[str, str]) -> str | None:
    return ", ".join(f"{title[t]} ({w})" for _, t, w in links) or None


def _says(st: Station, s: Step) -> str:
    return " ".join(words.says(st, s))


def _asked(st: Station, run: Run, who: str) -> list[str]:
    """What the replay had to leave open, in plain words."""
    out = []
    for (step, why), n in sorted(run.unknown.items()):
        t = st.step(step).title
        parts = count(n, "part")
        out.append(
            {
                "check": f"{t} in {who} couldn't be worked out for {parts}: the reading isn't in "
                "the past parts, or only the MES knows the answer. It was counted as a pass.",
                "formula": f"A formula in {t} in {who} is too complex to replay.",
                "hold": f"Studio couldn't work out when {t} in {who} holds. It was counted as "
                "no hold.",
                "way": f"After {t} in {who} a person chooses the way. The replay took the first "
                "one.",
                "kind": f"Studio doesn't know what {t} in {who} does, so the replay passed over "
                "it.",
            }[why]
        )
    return out


FIXES: dict[str, Callable[[str], str]] = {
    "never_back": lambda v: f"Set the {v} back to zero after a good part.",
    "never_released": lambda _: "Add a step where a named person releases the hold.",
}


def _check_effect(c: Change, ra: Run, rb: Run, fa: Run, fb: Run) -> Change:
    if c.setting in ("on_pass", "on_fail"):  # they only count; the check decides as before
        if any(why in ("formula", "hold") for run in (fa, fb, ra, rb) for _, why in run.unknown):
            return replace(c, tone="unknown", effect="The replay can't show what this does")
        moved = ra.holds != rb.holds or ra.stopped != rb.stopped
        effect = "Changes when the station holds" if moved else "No effect on these parts"
        return replace(c, tone="parts" if moved else "none", effect=effect)
    old, new = c.old_id or c.step_id, c.step_id
    assert old and new
    if (old, "check") in fa.unknown or (new, "check") in fb.unknown:
        return replace(c, tone="unknown", effect="The replay can't show what this does")
    diff = tuple(
        i
        for i, (x, y) in enumerate(zip(fa.results, fb.results, strict=False))
        if old in x.checks and new in y.checks and x.checks[old] != y.checks[new]
    )
    if not diff:
        return replace(c, effect="No past part gets a different result")
    get = "gets" if len(diff) == 1 else "get"
    effect = f"{count(len(diff), 'part')} {get} a different result"
    return replace(c, tone="parts", parts=diff, effect=effect)


def _effect(c: Change, a: Station, b: Station, ra: Run, rb: Run, fa: Run, fb: Run) -> Change:
    """One change with what it did to the past parts. `fa`, `fb`: the runs with no holds."""
    st, run, free = (b, rb, fb) if c.side == "after" else (a, ra, fa)
    if c.kind == "source":
        return replace(
            c, tone="unknown", effect="The replay can't show if both give the same reading"
        )
    if c.kind == "names" or c.step_id is None:
        return replace(c, effect="No effect on parts")
    step = st.step(c.step_id)
    if step.kind == "hold" and c.kind != "text":
        if run.stop_step == step.id:
            return replace(c, tone="stops", effect="Stops the station for good")
        held = len(run.holds)
        if held:
            did = "Held" if c.side == "before" else "Holds"
            return replace(c, tone="parts", effect=f"{did} the station {_times(held)}")
        return replace(c, effect="Never holds on these parts")
    if step.kind == "release" and c.kind in ("added", "removed"):
        n = len(run.holds) if run.stopped is None else 0
        return replace(
            c,
            tone="parts" if n else "none",
            effect=f"Starts the station again {_times(n)}" if n else "Never needed on these parts",
        )
    if step.kind == "check" and c.kind not in ("added", "removed"):
        return _check_effect(c, ra, rb, fa, fb)
    n = sum(c.step_id in r.steps for r in free.results)
    if not n:
        return replace(c, effect="No past part comes here")
    if step.kind == "screen" or c.kind == "text":
        return replace(
            c,
            tone="people",
            effect=f"Operators {'saw' if c.side == 'before' else 'see'} it on {count(n, 'part')}",
        )
    return replace(
        c,
        tone="parts",
        effect=f"{count(n, 'part')} {'went' if c.side == 'before' else 'go'} through it",
    )


def _why(b: Station, run: Run, parts: Sequence[Part]) -> tuple[str, list[str]]:
    assert run.stopped is not None and run.stop_step is not None
    p, hold = parts[run.stopped], b.step(run.stop_step)
    found = [f for f in find(b) if f.kind in FIXES]
    named = [words.label(n).lower() for n in hold.reads]
    when = (
        f"took the {named[0]} to its limit, so {hold.title} stops"
        if named
        else f"made {hold.title} stop"
    )
    text = f"Part {p.serial} {when} the station. " + " ".join(f"{f.title}." for f in found)
    return text.strip(), [FIXES[f.kind](words.label(f.value or "").lower()) for f in found]


def compare(a: Station, b: Station, parts: Sequence[Part], names: tuple[str, str]) -> Comparison:
    """`names`: how to call the two in a sentence, such as "version 7" and "version 8"."""
    was, now = names
    listed = changes(a, b)
    unread = [
        f"Studio didn't understand {count(len(st.not_read), 'part')} of {who}, so what "
        f"{'it does' if len(st.not_read) == 1 else 'they do'} isn't compared."
        for st, who in ((a, was), (b, now))
        if st.not_read
    ]
    if not parts:
        title = f"{count(len(listed), 'thing')} changed" if listed else "Nothing changed"
        return Comparison("no_parts", title, listed, unread)

    ra, rb = replay(a, parts), replay(b, parts)
    fa, fb = replay(a, parts, holds=False), replay(b, parts, holds=False)
    listed = [_effect(c, a, b, ra, rb, fa, fb) for c in listed]
    listed.sort(key=lambda c: _FIRST.index(c.tone))
    open_ = unread + _asked(a, fa, was) + _asked(b, fb, now)
    open_ += [
        f"{c.title}: from {c.before} to {c.after}. The replay used the recorded reading for both, "
        "so check that the new way gives the same one."
        for c in listed
        if c.kind == "source"
    ]
    different = [
        i
        for i, (x, y) in enumerate(zip(ra.results, rb.results, strict=False))
        if (x.passed, x.told) != (y.passed, y.told)
    ]
    upper = now[0].upper() + now[1:]
    held = len(rb.holds)
    verdict: Verdict = "different"
    why: str | None = None
    fix: list[str] = []
    if rb.stopped is not None:
        why, fix = _why(b, rb, parts)
    if ra.stopped != rb.stopped or (rb.stopped is not None and ra.stop_step != rb.stop_step):
        if rb.stopped is None:
            title = f"{upper} no longer stops the station"
        else:
            verdict, title = "stops", f"{upper} would stop the station for good"
    elif different:
        title = f"{count(len(different), 'part')} would end differently"
        if ra.holds != rb.holds:
            title += (
                f", and the station holds {_times(held)}" if held else ", and it no longer holds"
            )
    elif ra.holds != rb.holds:
        title = f"The station would hold {_times(held)}" if held else "The station no longer holds"
    else:
        n = len(rb.results)
        title = (
            f"All {count(n, 'part')} end the same way" if n > 1 else "The part ends the same way"
        )
        verdict = "to_check" if open_ else "same"
        if rb.stopped is not None:
            title = "Both versions stop the station for good"
            verdict = "stops"
    return Comparison(verdict, title, listed, open_, why, fix, ra, rb, different, (fa, fb))
