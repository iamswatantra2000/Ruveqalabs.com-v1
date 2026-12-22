"""Reads the "demo-mes/1" format (database/seeds/demo_mes): our own fake MES, not any vendor's.

The file is treated as hostile: a document type (the way in for outside entities and expansion
bombs) is refused, and so is anything over the limits below. Nothing in a file is ever run; its
formulas are matched as text. What we don't understand is listed in `not_read`, never dropped.
"""

from dataclasses import dataclass, field
from typing import Any
from xml.parsers import expat

from app.core.errors import AppError
from app.modules.studio.graph import KINDS, Link, Station, Step, Value, assignment, names_in

FORMAT = "demo-mes/1"
MAX_STATIONS, MAX_STEPS, MAX_TEXT = 200, 300, 500

NOT_A_PROCESS = AppError(
    422,
    "not_a_process",
    "This isn't a process file Studio can read. Export the process from your MES again, as "
    f"{FORMAT} XML.",
)
UNSAFE = AppError(
    422,
    "unsafe_file",
    "This file has a document type section, which can pull in outside content. Export it without "
    "one and load it again.",
)
TOO_BIG = AppError(
    422,
    "too_many_steps",
    f"This file is over {MAX_STATIONS} stations or {MAX_STEPS} steps in a station. Export one "
    "line at a time.",
)

SETTINGS = {
    "sets", "tag", "query", "text", "service", "value", "min", "max", "equals", "on_pass",
    "on_fail", "when", "message", "role", "resets", "tries",
}  # fmt: skip


class _Unsafe(Exception):
    pass


class _TooBig(Exception):
    pass


@dataclass(slots=True)
class _Open:
    line: str
    code: str
    name: str
    version: str
    values: list[Value] = field(default_factory=list)
    steps: list[tuple[str, str, str, dict[str, str]]] = field(default_factory=list)
    links: list[Link] = field(default_factory=list)
    not_read: list[str] = field(default_factory=list)


# expat codes for "ended too early": no element, unclosed token, half a letter, unclosed CDATA
_EARLY = {3, 5, 6, 20}


def _broken(r: "_Reader", code: int, line: int) -> AppError:
    at = r.at.code if r.at else None
    if not r.root:
        return NOT_A_PROCESS
    if code not in _EARLY:
        return AppError(
            422,
            "file_damaged",
            f"It is damaged at line {line}" + (f", in station {at}" if at else "") + ". Export it "
            "again from your MES and load the new file. Nothing was saved.",
            {"station": at},
        )
    where = f"in the middle of station {at}" if at else "before its last line"
    return AppError(
        422,
        "file_stops",
        f"It ends {where}, so the export probably stopped early. Export it again from your MES "
        "and load the new file. Nothing was saved.",
        {"station": at},
    )


def _wrong(code: str, what: str) -> AppError:
    return AppError(
        422, "station_unclear", f"Station {code} {what}. Nothing was saved.", {"station": code}
    )


class _Reader:
    def __init__(self) -> None:
        self.line = ""
        self.root = False
        self.at: _Open | None = None
        self.done: list[_Open] = []

    def start(self, tag: str, a: dict[str, str]) -> None:
        if any(len(v) > MAX_TEXT for v in a.values()):
            raise _TooBig
        if not self.root:
            if tag != "plant_process" or a.get("format") != FORMAT:
                raise NOT_A_PROCESS
            self.root, self.line = True, a.get("line", "")
        elif tag == "station":
            if self.at is not None:
                raise _wrong(self.at.code, "has another station inside it")
            self.at = _Open(self.line, a.get("id", ""), a.get("name", ""), a.get("version", ""))
        elif self.at is None:
            raise NOT_A_PROCESS
        elif tag == "value" and a.get("name"):
            self.at.values.append(Value(a["name"], a.get("type", "text")))
        elif tag == "step" and a.get("id"):
            sid, title = a["id"], a.get("title") or a["id"]
            kind = a.get("kind", "")
            if kind not in KINDS:
                self.at.not_read.append(f"{title}: a kind of step Studio doesn't know ({kind})")
            rest = {k: v for k, v in a.items() if k not in ("id", "kind", "title")}
            for k in sorted(rest.keys() - SETTINGS):
                self.at.not_read.append(f"{title}: the setting “{k}”")
            self.at.steps.append((sid, kind, title, rest))
            if len(self.at.steps) > MAX_STEPS:
                raise _TooBig
        elif tag == "link" and a.get("from") and a.get("to"):
            self.at.links.append(Link(a["from"], a["to"], a.get("when", "always")))
        else:
            self.at.not_read.append(f"A part of the file called “{tag}”")

    def end(self, tag: str) -> None:
        if tag == "station" and self.at is not None:
            self.done.append(self.at)
            self.at = None
            if len(self.done) > MAX_STATIONS:
                raise _TooBig


def _step(raw: tuple[str, str, str, dict[str, str]], known: set[str], not_read: list[str]) -> Step:
    sid, kind, title, a = raw
    reads = [n for k in ("value", "when") if k in a for n in names_in(a[k], known)]
    writes: list[tuple[str, str]] = []
    if "sets" in a:
        writes.append((a["sets"], "set"))
    if "resets" in a:
        writes.append((a["resets"], "back"))
    for k in ("on_pass", "on_fail"):
        if k in a:
            did = assignment(a[k])
            if did is None:
                not_read.append(f"{title}: the formula “{a[k]}”")
                continue
            writes.append(did[0])
            reads += names_in(did[1], known)
    return Step(sid, kind, title, a, tuple(dict.fromkeys(reads)), tuple(dict.fromkeys(writes)))


def _close(s: _Open) -> Station:
    if not s.code or not s.steps:
        raise _wrong(s.code or "without a number", "has no steps")
    if not s.version.isdigit() or len(s.version) > 9:
        raise _wrong(s.code, "has no version number")
    ids = [x[0] for x in s.steps]
    if len(set(ids)) != len(ids):
        raise _wrong(s.code, "has two steps with the same name")
    lost = [k for k in s.links if k.source not in ids or k.target not in ids]
    if lost:
        raise _wrong(s.code, f"points to a step that isn't there ({lost[0].target})")
    known = {v.name for v in s.values}
    steps = tuple(_step(x, known, s.not_read) for x in s.steps)
    return Station(
        s.line, s.code, s.name or s.code, int(s.version), tuple(s.values), steps,
        tuple(dict.fromkeys(s.links)), tuple(dict.fromkeys(s.not_read)),
    )  # fmt: skip


def read(data: bytes) -> list[Station]:
    r = _Reader()
    p = expat.ParserCreate()
    p.StartElementHandler = r.start
    p.EndElementHandler = r.end

    def refuse(*_: Any) -> None:
        raise _Unsafe

    p.StartDoctypeDeclHandler = refuse
    p.EntityDeclHandler = refuse
    try:
        p.Parse(data, True)
    except _Unsafe:
        raise UNSAFE from None
    except _TooBig:
        raise TOO_BIG from None
    except expat.ExpatError as exc:
        raise _broken(r, exc.code, exc.lineno) from None
    except (ValueError, LookupError):  # an encoding expat doesn't know
        raise NOT_A_PROCESS from None
    if not r.done:
        raise NOT_A_PROCESS
    codes = [s.code for s in r.done]
    twice = next((c for c in codes if codes.count(c) > 1), None)
    if twice:
        raise _wrong(twice, "is in this file twice")
    return [_close(s) for s in r.done]
