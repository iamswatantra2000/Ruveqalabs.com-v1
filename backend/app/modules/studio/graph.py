"""One process of one station as a typed graph (ADR-020). Pure: no database, no file format.

Every reader turns a plant's own file into this, and everything else in Studio works on it. All
values are named here, so nothing passes quietly between steps.
"""

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from typing import Any

KINDS = ("scan", "read", "check", "screen", "send", "machine", "hold", "release")

# What a step does with each value: "set" once, "add" to it, or put it "back" to zero.
Change = tuple[str, str]


@dataclass(frozen=True, slots=True)
class Value:
    name: str
    type: str


@dataclass(frozen=True, slots=True)
class Step:
    id: str
    kind: str
    title: str
    settings: dict[str, str] = field(default_factory=dict)
    reads: tuple[str, ...] = ()
    writes: tuple[Change, ...] = ()


@dataclass(frozen=True, slots=True)
class Link:
    source: str
    target: str
    when: str  # "always", "pass", "fail", or the plant's own words


@dataclass(frozen=True, slots=True)
class Station:
    line: str
    code: str
    name: str
    version: int
    values: tuple[Value, ...]
    steps: tuple[Step, ...]
    links: tuple[Link, ...]
    not_read: tuple[str, ...] = ()  # what the reader didn't understand, in plain words

    def to_dict(self) -> dict[str, Any]:
        """JSON-ready: exactly what comes back when it is read from the database."""
        out: dict[str, Any] = json.loads(json.dumps(asdict(self)))
        return out

    @staticmethod
    def from_dict(d: dict[str, Any]) -> "Station":
        return Station(
            line=d["line"],
            code=d["code"],
            name=d["name"],
            version=d["version"],
            values=tuple(Value(**v) for v in d["values"]),
            steps=tuple(
                Step(
                    s["id"],
                    s["kind"],
                    s["title"],
                    dict(s["settings"]),
                    tuple(s["reads"]),
                    tuple((n, how) for n, how in s["writes"]),
                )
                for s in d["steps"]
            ),
            links=tuple(Link(**k) for k in d["links"]),
            not_read=tuple(d["not_read"]),
        )

    def fingerprint(self) -> str:
        """The same process gives the same fingerprint, however its file was laid out. The order
        of steps counts: the first one is where the process starts."""
        d = self.to_dict()
        d["values"].sort(key=lambda v: v["name"])
        d["links"].sort(key=lambda k: (k["source"], k["target"], k["when"]))
        d["not_read"].sort()
        text = json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return hashlib.sha256(text.encode()).hexdigest()

    def step(self, step_id: str) -> Step:
        return next(s for s in self.steps if s.id == step_id)


_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def names_in(text: str, known: set[str]) -> tuple[str, ...]:
    """The values a formula mentions, in order, each once."""
    return tuple(dict.fromkeys(n for n in _NAME.findall(text) if n in known))


_ASSIGN = re.compile(r"\s*([A-Za-z_]\w*)\s*=\s*([^=].*?)\s*")


def assignment(text: str) -> tuple[Change, str] | None:
    """What "fail_count = fail_count + 1" does: (("fail_count", "add"), its right side). None when
    it isn't one assignment. It is only matched as text, never run."""
    m = _ASSIGN.fullmatch(text)
    if not m:
        return None
    name, right = m.groups()
    if name in _NAME.findall(right):
        return (name, "add"), right
    return (name, "back" if re.fullmatch(r"0+(\.0+)?", right) else "set"), right
