"""An answer's whole list as an Excel file, for the people who have to act on it: the warehouse
that blocks the parts, the customer who holds them."""

import io
import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any
from zoneinfo import ZoneInfo

import xlsxwriter  # type: ignore[import-untyped]

TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
MOST = 50_000  # rows in one file; a longer list has no download, never a shortened one
HEAD = 4  # rows above the table's own heading


@dataclass(frozen=True, slots=True)
class File:
    name: str
    data: bytes


def name(*parts: str) -> str:
    """A file name that is safe in a header and on any computer."""
    said = "-".join(p for p in (re.sub(r"[^A-Za-z0-9._]+", "-", x).strip("-.") for x in parts) if p)
    return f"{said or 'list'}.xlsx"


def build(
    title: str,
    about: Sequence[str],
    columns: Sequence[tuple[str, str, str]],  # key, heading, kind
    rows: Sequence[dict[str, str | None]],
    time_zone: str,
) -> bytes:
    """Every value is written as text, a number or a time, never as a formula: a part number that
    starts with "=" stays a part number."""
    out = io.BytesIO()
    zone = ZoneInfo(time_zone)
    book = xlsxwriter.Workbook(out, {"in_memory": True})
    page = book.add_worksheet("List")
    bold = book.add_format({"bold": True, "font_size": 14})
    head = book.add_format({"bold": True, "bottom": 1})
    at = book.add_format({"num_format": "d mmm yyyy hh:mm", "align": "left"})
    day = book.add_format({"num_format": "d mmm yyyy", "align": "left"})
    number = book.add_format({"num_format": "#,##0", "align": "left"})
    page.write_string(0, 0, title, bold)
    for i, line in enumerate(about[: HEAD - 2], start=1):
        page.write_string(i, 0, line)
    for c, (key, label, kind) in enumerate(columns):
        page.write_string(HEAD, c, label, head)
        longest = max((len(r.get(key) or "") for r in rows[:1000]), default=0)
        page.set_column(c, c, 18 if kind == "time" else min(60, max(len(label), longest) + 3))
    for r, row in enumerate(rows, start=HEAD + 1):
        for c, (key, _, kind) in enumerate(columns):
            value = row.get(key)
            if not value:
                continue
            if kind == "time":
                if len(value) == 10:
                    page.write_datetime(r, c, date.fromisoformat(value), day)
                else:
                    local = datetime.fromisoformat(value).astimezone(zone).replace(tzinfo=None)
                    page.write_datetime(r, c, local, at)
            elif kind == "number":
                page.write_number(r, c, int(value.replace(",", "")), number)
            else:
                page.write_string(r, c, value)
    page.freeze_panes(HEAD + 1, 1)
    page.autofilter(HEAD, 0, HEAD + len(rows), len(columns) - 1)
    page.set_landscape()
    page.fit_to_pages(1, 0)
    page.repeat_rows(HEAD)
    book.close()
    return out.getvalue()


def kinds(columns: Sequence[Any]) -> list[tuple[str, str, str]]:
    return [(c.key, c.label, "number" if c.key == "pieces" else c.kind) for c in columns]
