"""How one file writes its dates and numbers. Never guess: a wrong guess loads wrong evidence.

Plants type "05/11/2026" for 5 November or for May 11, and "1,234" for 1234 or for 1.234. The rule
for every value stored as text (real Excel dates and numbers have no such doubt):
1. A value that can only be read one way is read that way ("20/11/2026", "1,234.5", "12,5").
2. A value that could be read two ways follows the clear values of the same file.
3. If the file has no clear value to follow, the person is asked once (a question on the import).
4. If the file's clear values disagree, the unclear ones are errors: no answer could be right.

Dates with "-" or "." are day first (the template's own format, and how "." dates are written);
only "/" is used both ways. ISO dates (2026-11-05) are always clear.
"""

import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Literal

from app.modules.ingestion.reader import Sheet
from app.modules.ingestion.template import Template, norm

DT_RE = re.compile(
    r"^(\d{1,2})([-/.])(\d{1,2})\2(\d{4})"
    r"(?:[ T]+(\d{1,2}):(\d{2})(?::(\d{2}))?(?:\s*([AP])\.?M\.?)?)?$",
    re.IGNORECASE,
)
# "21 Nov 2026 14:05", "21-NOV-2026": always clear, so never asked.
MONTH_RE = re.compile(
    r"(\d{1,2})[-/. ]([A-Za-z]{3,9})[-/., ]+(\d{4})(?:[ T]+(\d{1,2}:\d{2}.*))?", re.IGNORECASE
)
_PLAIN = re.compile(r"\d+")
_SPACED = re.compile(r"[+-]?\d{1,3}(?:[   '’]\d{3})+(?:[.,]\d+)?")
# Thousands groups, Western (1,234,567) and Indian (12,34,567): the last group always has 3 digits.
_GROUPED = {
    c: re.compile(rf"\d{{1,3}}(?:{re.escape(c)}\d{{2,3}})*{re.escape(c)}\d{{3}}") for c in ".,"
}
_OTHER = {".": ",", ",": "."}

Key = Literal["date_order", "decimal"]
OPTIONS: dict[str, tuple[str, str]] = {"date_order": ("dmy", "mdy"), "decimal": (".", ",")}


@dataclass(frozen=True, slots=True)
class Number:
    """A number typed as text. `decimal` is the decimal mark it proves; `unclear` values read as
    either `by_mark["."]` or `by_mark[","]`."""

    value: float
    decimal: str | None = None
    by_mark: dict[str, float] | None = None

    @property
    def unclear(self) -> bool:
        return self.by_mark is not None


def read_number(text: str) -> Number | None:
    """None when the text isn't a number."""
    s = text.strip()
    if _SPACED.fullmatch(s):  # "1 234,5", "1'234.5"
        s = re.sub(r"[   '’]", "", s)
    sign = -1.0 if s[:1] == "-" else 1.0
    s = s[1:] if s[:1] in ("+", "-") else s
    if _PLAIN.fullmatch(s):
        return Number(sign * float(s))
    if re.fullmatch(r"\d+(?:\.\d+)?[eE][+-]?\d{1,2}", s):
        return Number(sign * float(s))
    marks = [c for c in s if c in ".,"]
    if not marks or not re.fullmatch(r"[\d.,]+", s):
        return None
    last = marks[-1]
    if len(set(marks)) == 2:  # both marks: the last one is the decimal mark
        whole, _, rest = s.rpartition(last)
        if marks.count(last) > 1 or not rest or not _GROUPED[_OTHER[last]].fullmatch(whole):
            return None
        return Number(sign * float(f"{whole.replace(_OTHER[last], '')}.{rest}"), last)
    if len(marks) > 1:  # one mark, repeated: it separates thousands
        if not _GROUPED[last].fullmatch(s):
            return None
        return Number(sign * float(s.replace(last, "")), _OTHER[last])
    whole, _, rest = s.partition(last)
    if not rest:
        return None
    as_decimal = sign * float(f"{whole or '0'}.{rest}")
    if len(rest) == 3 and 1 <= len(whole) <= 3 and not whole.startswith("0"):
        as_whole = sign * float(whole + rest)
        return Number(as_decimal, None, {last: as_decimal, _OTHER[last]: as_whole})
    return Number(as_decimal, last)


def slash_order(text: str) -> str | None:
    """What a "/" date says about day and month order: dmy, mdy, "unclear", or None (nothing)."""
    m = DT_RE.match(text.strip())
    if not m or m[2] != "/":
        return None
    a, b = int(m[1]), int(m[3])
    if a > 12 >= b:
        return "dmy"
    if b > 12 >= a:
        return "mdy"
    return "unclear" if a != b and a <= 12 else None


@dataclass
class _Seen:
    proof: dict[str, str] = field(default_factory=dict)  # reading -> first clear value
    unclear: int = 0
    example: dict[str, Any] | None = None  # the first unclear cell


@dataclass(frozen=True, slots=True)
class Formats:
    """How to read this file's unclear values: a reading, "mixed" (the file uses both) or None
    (not known until the person answers)."""

    date_order: str | None
    decimal: str | None
    questions: list[dict[str, Any]]  # asked because the file doesn't say, answered or not
    pending: bool  # at least one question has no answer yet
    notes: list[tuple[str, str]]  # (code, message): what was read from the file itself


Columns = Callable[[Sheet], list[tuple[str, int]]]  # a sheet's ("time" | "number", column index)


def template_columns(tpl: Template) -> Columns:
    def columns(sheet: Sheet) -> list[tuple[str, int]]:
        spec = tpl.sheet(sheet.name)
        if spec is None:
            return []
        keys = {norm(h): i for i, h in enumerate(sheet.headers) if h}
        return [
            (col.kind, keys[norm(h)])
            for col in spec.cols
            if col.kind != "text"
            for h in (col.name, *col.alt_units)
            if norm(h) in keys
        ]

    return columns


def _cells(sheets: list[Sheet], columns: Columns) -> Iterator[tuple[str, Sheet, int, str, str]]:
    """(kind, sheet, Excel row, header, text) for every text cell in a date or number column."""
    for sheet in sheets:
        cols = columns(sheet)
        for row, values in sheet.rows:
            for kind, i in cols:
                v = values[i] if i < len(values) else None
                if isinstance(v, str) and v.strip():
                    yield kind, sheet, row, sheet.headers[i], v.strip()


def _day(text: str, order: str) -> str:
    m = DT_RE.match(text)
    assert m is not None
    a, b = int(m[1]), int(m[3])
    day, month = (a, b) if order == "dmy" else (b, a)
    return f"{day} {datetime(2000, month, 1):%B} {m[4]}"


def _question(key: Key, seen: _Seen) -> dict[str, Any]:
    assert seen.example is not None
    text = seen.example["value"]
    if key == "date_order":
        reads = {o: _day(text, o) for o in OPTIONS[key]}
    else:
        n = read_number(text)
        assert n is not None and n.by_mark is not None
        reads = {o: f"{n.by_mark[o]:.15g}" for o in OPTIONS[key]}
    return {
        "key": key,
        "count": seen.unclear,
        **seen.example,
        "options": [{"value": o, "reads_as": reads[o]} for o in OPTIONS[key]],
    }


def find(sheets: list[Sheet], columns: Columns, read_as: dict[str, str]) -> Formats:
    """Work out the file's formats from its clear values, then from `read_as` (the answers)."""
    dates, numbers = _Seen(), _Seen()
    day_first_elsewhere = False
    for kind, sheet, row, header, text in _cells(sheets, columns):
        if kind == "time":
            seen, says = dates, slash_order(text)
            m = DT_RE.match(text)
            if m and m[2] != "/":
                day_first_elsewhere = True
        else:
            n = read_number(text)
            seen = numbers
            says = None if n is None else "unclear" if n.unclear else n.decimal
        if says == "unclear":
            seen.unclear += 1
            if seen.example is None:
                seen.example = {"sheet": sheet.name, "row": row, "column": header, "value": text}
        elif says:
            seen.proof.setdefault(says, text)

    questions: list[dict[str, Any]] = []
    notes: list[tuple[str, str]] = []
    pending = False

    def settle(key: Key, seen: _Seen, mixed: bool) -> str | None:
        nonlocal pending
        if mixed:
            return "mixed"
        if seen.proof:
            return next(iter(seen.proof))
        if not seen.unclear:
            return None
        questions.append(_question(key, seen))
        answer = read_as.get(key)
        if answer is None:
            pending = True
        return answer

    order = settle(
        "date_order",
        dates,
        len(dates.proof) > 1 or ("mdy" in dates.proof and day_first_elsewhere),
    )
    decimal = settle("decimal", numbers, len(numbers.proof) > 1)
    if dates.example and order in dates.proof:
        how = "day first" if order == "dmy" else "month first"
        notes.append(
            (
                "date_order_used",
                f"Dates like {dates.example['value']} are read {how}. "
                f"{dates.proof[order]} in this file shows it.",
            )
        )
    if numbers.example and decimal in numbers.proof:
        notes.append(
            (
                "decimal_used",
                f"Numbers like {numbers.example['value']} are read with "
                f"'{decimal}' as the decimal mark. {numbers.proof[decimal]} in this file shows it.",
            )
        )
    return Formats(order, decimal, questions, pending, notes)
