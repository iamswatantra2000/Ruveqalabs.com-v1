"""The Excel list of an answer."""

import io
from datetime import datetime

from openpyxl import load_workbook  # type: ignore[import-untyped]

from app.modules.ask import sheet


def test_values_are_written_as_what_they_are() -> None:
    columns = [
        ("number", "Lot", "code"),
        ("at", "Finished", "time"),
        ("pieces", "Pieces", "number"),
    ]
    row: dict[str, str | None] = {
        "number": "=1+1",
        "at": "2026-11-18T00:39:50+00:00",
        "pieces": "1,200",
    }
    rows: list[dict[str, str | None]] = [row, {"number": "007"}]
    data = sheet.build("Title", ["About"], columns, rows, "Asia/Kolkata")
    page = load_workbook(io.BytesIO(data)).active
    assert (page["A6"].value, page["A6"].data_type) == ("=1+1", "s")  # text, never a formula
    assert page["B6"].value == datetime(2026, 11, 18, 6, 9, 50)
    assert (page["C6"].value, page["A7"].value) == (1200, "007")
    assert page.auto_filter.ref == "A5:C7"


def test_file_names_are_safe() -> None:
    assert sheet.name("", 'ML-88"/..\\15\r\nx', "Parts") == "ML-88-..-15-x-Parts.xlsx"
    assert sheet.name("", "रोल") == "list.xlsx"
