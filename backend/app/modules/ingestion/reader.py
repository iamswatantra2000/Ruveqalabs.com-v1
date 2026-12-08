"""Read an uploaded file into sheets of rows. Template-agnostic: knows Excel, not our tables.

Real exports are messy: title rows above the header, hidden pivot sheets, trailing blank rows.
Row numbers stay Excel row numbers (header on row 1 -> first data row is 2), because the report
tells people which row to fix in their own file.
"""

import io
from dataclasses import dataclass, field
from typing import Any

from python_calamine import CalamineWorkbook, SheetVisibleEnum

from app.modules.ingestion.issues import Issue

HEADER_SEARCH_ROWS = 10
EXCEL_MAGIC = (b"PK\x03\x04", b"\xd0\xcf\x11\xe0")  # .xlsx (zip), .xls (OLE)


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


def _is_blank(v: Any) -> bool:
    return v is None or (isinstance(v, str) and not v.strip())


def _header_index(values: list[list[Any]]) -> int | None:
    """The header among the first rows: the all-text row with the most filled cells (2+).
    Title and "exported on" lines above it have fewer cells, so they're skipped."""
    best, best_n = None, 1
    for i, row in enumerate(values[:HEADER_SEARCH_ROWS]):
        filled = [v for v in row if not _is_blank(v)]
        if len(filled) > best_n and all(isinstance(v, str) for v in filled):
            best, best_n = i, len(filled)
    return best


def read_workbook(data: bytes) -> tuple[list[Sheet], list[Issue]]:
    """Visible sheets with their header and data rows, plus notes about what was skipped."""
    if not data.startswith(EXCEL_MAGIC):
        if _looks_like_csv(data):
            raise FileBlocked(
                "csv_not_yet",
                "CSV files can't be imported yet. Upload the Excel export; CSV support comes "
                "with the press-monitor and alarm files.",
            )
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
        h = _header_index(values)
        if h is None:
            continue
        if h > 0:
            notes.append(
                Issue(
                    "info",
                    "header_found",
                    f"Header found on row {h + 1}; rows 1-{h} skipped.",
                    sheet=meta.name,
                    row=h + 1,
                )
            )
        headers = [str(v).strip() if not _is_blank(v) else "" for v in values[h]]
        sheet = Sheet(meta.name, h + 1, headers)
        for i in range(h + 1, len(values)):
            row = values[i]
            if all(_is_blank(v) for v in row):
                continue
            sheet.rows.append((i + 1, list(row) + [None] * (len(headers) - len(row))))
        sheets.append(sheet)

    if not any(s.rows for s in sheets):
        raise FileBlocked("no_rows", "No rows found.")
    return sheets, notes


def _looks_like_csv(data: bytes) -> bool:
    try:
        head = data[:4096].decode("utf-8-sig")
    except UnicodeDecodeError:
        return False
    first = head.split("\n", 1)[0]
    return not head.startswith("%PDF") and any(d in first for d in (",", ";", "\t"))
