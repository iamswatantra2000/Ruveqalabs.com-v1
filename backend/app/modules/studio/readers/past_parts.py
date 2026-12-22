"""Reads past parts from a CSV: the serial, the time, and one column per value the process uses.
A stand-in until the connector brings them from the MES (development plan, phase 3)."""

import csv
import io
from datetime import datetime
from zoneinfo import ZoneInfo

from app.core.errors import AppError
from app.modules.studio.replay import Part, Reading

MAX_PARTS = 50_000
MAX_CELL = 200


def _bad(code: str, message: str) -> AppError:
    return AppError(422, code, f"{message} Nothing was saved.")


NOT_CSV = _bad("not_parts", "This isn't a CSV file Studio can read. Save it as CSV (UTF-8).")


def _value(text: str, comma: bool) -> Reading:
    t = text.strip()
    if not t:
        return None
    try:
        return float(t.replace(",", ".") if comma else t)
    except ValueError:
        return t


def read(data: bytes, time_zone: str, wanted: set[str]) -> tuple[list[Part], list[str]]:
    """The parts, oldest first, and the names of the values the file has. `wanted`: the values the
    station's versions read; other columns are passed over. A time without an offset is the
    plant's own."""
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise NOT_CSV from None
    if "\x00" in text:
        raise NOT_CSV
    semi = text.split("\n", 1)[0].count(";") > 0
    rows = csv.reader(io.StringIO(text), delimiter=";" if semi else ",")
    try:
        head = [c.strip().lower() for c in next(rows, [])]
    except csv.Error:
        head = []
    if "serial" not in head or "time" not in head:
        raise _bad("no_columns", "The first row must name the columns, with “serial” and “time”.")
    # The serial names the part; read as a number it would lose its zeros.
    names = {n.lower(): n for n in wanted if n.lower() not in ("serial", "time")}
    cols = {names[c]: i for i, c in enumerate(head) if c in names}
    if not cols:
        need = ", ".join(sorted(names.values())) or "a value"
        raise _bad("no_values", f"No column holds a value this station uses. It needs: {need}.")
    zone, si, ti = ZoneInfo(time_zone), head.index("serial"), head.index("time")
    out: list[Part] = []
    try:
        for n, row in enumerate(rows, 2):
            if not any(c.strip() for c in row):
                continue
            if len(row) != len(head) or any(len(c) > MAX_CELL for c in row):
                raise _bad("bad_row", f"Row {n} doesn't have the same columns as the first row.")
            if not row[si].strip():
                raise _bad("bad_row", f"Row {n} has no serial.")
            try:
                at = datetime.fromisoformat(row[ti].strip())
            except ValueError:
                raise _bad(
                    "bad_row",
                    f"The time in row {n} isn't clear. Write it like 2026-11-24 06:00:00.",
                ) from None
            at = at if at.tzinfo else at.replace(tzinfo=zone)
            out.append(
                Part(row[si].strip(), at, {v: _value(row[i], semi) for v, i in cols.items()})
            )
            if len(out) > MAX_PARTS:
                raise AppError(
                    422,
                    "too_many_parts",
                    f"This file is over {MAX_PARTS:,} parts. Export a shorter time.",
                )
    except csv.Error:
        raise NOT_CSV from None
    if not out:
        raise _bad("no_parts", "This file has no parts in it.")
    return sorted(out, key=lambda p: p.at), sorted(cols)
