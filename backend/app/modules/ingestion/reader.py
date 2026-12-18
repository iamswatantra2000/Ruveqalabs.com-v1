"""Read an uploaded file into sheets of rows. Template-agnostic: knows Excel, not our tables.

Real exports are messy: title rows above the header, hidden pivot sheets, trailing blank rows.
Row numbers stay Excel row numbers (header on row 1 -> first data row is 2), because the report
tells people which row to fix in their own file.
"""

import csv
import io
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any

from python_calamine import CalamineWorkbook, SheetVisibleEnum

from app.modules.ingestion.issues import Issue

HEADER_SEARCH_ROWS = 10
EXCEL_MAGIC = (b"PK\x03\x04", b"\xd0\xcf\x11\xe0")  # .xlsx (zip), .xls (OLE)


def key(header: str) -> str:
    """'Part ID', 'part_id' and 'PART-ID' are one column. Keeps every script's letters."""
    h = unicodedata.normalize("NFKC", header).casefold()
    return re.sub(r"[\W_]+", "", h) or header.strip()


class FileBlocked(Exception):
    """The file can't be checked at all (not a workbook, no rows, uploaded before...)."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass
class Sheet:
    name: str
    header_row: int  # Excel row number of the header
    headers: list[str]
    rows: list[tuple[int, list[Any]]] = field(default_factory=list)  # (Excel row, values)

    @property
    def keys(self) -> list[str]:
        """One key per column, for matching columns by name (layouts.py)."""
        return [key(h) for h in self.headers]


def _is_blank(v: Any) -> bool:
    return v is None or (isinstance(v, str) and not v.strip())


def _headers(values: list[Any]) -> list[str]:
    """Header texts; a name used twice gets a number, so each column keeps its own."""
    out: list[str] = []
    seen: set[str] = set()
    for v in values:
        h = "" if _is_blank(v) else str(v).strip()
        base, n = h, 1
        while h and key(h) in seen:
            n += 1
            h = f"{base} ({n})"
        seen.add(key(h))
        out.append(h)
    return out


def _sheet(name: str, values: list[list[Any]], notes: list[Issue]) -> Sheet | None:
    """The sheet's header and data rows; None when no header is found."""
    h = _header_index(values)
    if h is None:
        return None
    if h > 0:
        notes.append(
            Issue(
                "info",
                "header_found",
                f"Header found on row {h + 1}; rows 1-{h} skipped.",
                sheet=name,
                row=h + 1,
            )
        )
    sheet = Sheet(name, h + 1, _headers(values[h]))
    for i in range(h + 1, len(values)):
        row = values[i]
        if all(_is_blank(v) for v in row):
            continue
        sheet.rows.append((i + 1, list(row) + [None] * (len(sheet.headers) - len(row))))
    return sheet


def _header_index(values: list[list[Any]]) -> int | None:
    """The header among the first rows: the all-text row with the most filled cells (2+).
    Title and "exported on" lines above it have fewer cells, so they're skipped."""
    best, best_n = None, 1
    for i, row in enumerate(values[:HEADER_SEARCH_ROWS]):
        filled = [v for v in row if not _is_blank(v)]
        if len(filled) > best_n and all(
            isinstance(v, str) and not isinstance(v, _Value) for v in filled
        ):
            best, best_n = i, len(filled)
    return best


def read_workbook(data: bytes, name: str = "File") -> tuple[list[Sheet], list[Issue]]:
    """Visible sheets with their header and data rows, plus notes about what was skipped. A CSV
    file is one sheet, named after the file."""
    if not data.startswith(EXCEL_MAGIC):
        if (text := _csv_text(data)) is not None:
            return _read_csv(text, name)
        raise FileBlocked("not_excel_or_csv", "This isn't an Excel or CSV file.")
    try:
        wb = CalamineWorkbook.from_filelike(io.BytesIO(data))
    except Exception as exc:  # calamine raises its own error types for broken zips
        raise FileBlocked("not_excel_or_csv", "This isn't an Excel or CSV file.") from exc

    notes: list[Issue] = []
    sheets: list[Sheet] = []
    for meta in wb.sheets_metadata:
        if meta.visible != SheetVisibleEnum.Visible:
            notes.append(
                Issue("info", "hidden_sheet_ignored", "Hidden sheet ignored.", sheet=meta.name)
            )
            continue
        values = wb.get_sheet_by_name(meta.name).to_python(skip_empty_area=False)
        if sheet := _sheet(meta.name, values, notes):
            sheets.append(sheet)

    if not any(s.rows for s in sheets):
        raise FileBlocked("no_rows", "No rows found.")
    return sheets, notes


DELIMITERS = ",;\t|"


def _csv_text(data: bytes) -> str | None:
    """The file as text, or None when it isn't a table in text form."""
    if data.startswith(b"%PDF"):
        return None
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        encodings = ["utf-16"]  # Excel's "Unicode text"
    else:
        encodings = ["utf-8-sig", "cp1252"]
    for enc in encodings:
        try:
            text = data.decode(enc)
        except UnicodeDecodeError:
            continue
        if "\0" in text:
            return None
        return text if any(d in text[:4096] for d in DELIMITERS) else None
    return None


def _delimiter(lines: list[str]) -> str:
    """The mark that splits the first lines into the most columns, most evenly."""

    def score(d: str) -> tuple[int, int]:
        widths = [len(r) for r in csv.reader(lines, delimiter=d)]
        common = max(set(widths), key=lambda w: (widths.count(w), w))
        return (widths.count(common) if common > 1 else 0, common)

    return max(DELIMITERS, key=score)


_VALUE = re.compile(r"[+-]?[\d.,:/\-T ]*\d[\d.,:/\-TZ ]*")  # a number, date or time


def _read_csv(text: str, name: str) -> tuple[list[Sheet], list[Issue]]:
    lines = text.splitlines(keepends=True)
    skipped = 0
    if lines and (m := re.fullmatch(r'"?sep=(.)"?\s*', lines[0])):  # Excel's own hint
        delimiter, lines, skipped = m[1], lines[1:], 1
    else:
        delimiter = _delimiter(lines[:50])
    values: list[list[Any]] = [[] for _ in range(skipped)]
    try:
        for row in csv.reader(lines, delimiter=delimiter):
            cells = [v.strip() or None for v in row]
            if len(values) < HEADER_SEARCH_ROWS:
                # Everything in a CSV is text: mark values, so a data row can't pass for the header.
                cells = [_Value(v) if v and _VALUE.fullmatch(v) else v for v in cells]
            values.append(cells)
    except csv.Error as exc:
        raise FileBlocked("not_excel_or_csv", "This CSV file is damaged. Export it again.") from exc
    notes: list[Issue] = []
    sheet = _sheet(name, values, notes)
    if sheet is None or not sheet.rows:
        raise FileBlocked("no_rows", "No rows found.")
    return [sheet], notes


class _Value(str):
    """CSV text that is a number, date or time."""

    __slots__ = ()
