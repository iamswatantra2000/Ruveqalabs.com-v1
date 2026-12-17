"""The 8D report as a Word file: the PDF's content and order, but editable, because most
customers want the 8D pasted into their own form. Filling a customer's own template comes when a
pilot customer gives us one."""

from __future__ import annotations

import io
from datetime import UTC, datetime
from typing import Any

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

from app.core.times import plant_time
from app.modules.eightd.pdf import confirmed, day, glance_rows, info_rows, source_line, when
from app.modules.eightd.service import SECTIONS, how_known

MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _clean(text: str | None) -> str:
    """Word's XML can't hold control characters, which pasted complaint text can contain."""
    return "".join(c for c in (text or "—") if c in "\n\t" or ord(c) >= 32)


def _table(doc: Any, rows: list[list[str]], widths: list[int], *, head: bool = False) -> None:
    table = doc.add_table(rows=0, cols=len(widths), style="Table Grid")
    table.autofit = False
    for column, width in zip(table.columns, widths, strict=True):
        column.width = Mm(width)
    for r, values in enumerate(rows):
        cells = table.add_row().cells
        for c, (value, width) in enumerate(zip(values, widths, strict=True)):
            cells[c].width = Mm(width)
            para = cells[c].paragraphs[0]
            para.paragraph_format.space_before = para.paragraph_format.space_after = Pt(2)
            run = para.add_run(_clean(value))
            run.font.size = Pt(9)
            run.bold = (head and r == 0) or (not head and c == 0)
    doc.add_paragraph()


def _actions(ncr: dict[str, Any]) -> list[list[str]]:
    return [
        [
            a["kind"].capitalize(),
            a["title"],
            a["owner"],
            day(a["due_on"]),
            a.get("check") or "—",
            (a.get("evidence") or "Done") if a["status"] == "done" else "Open",
        ]
        for a in ncr.get("actions") or []
    ]


def build(ncr: dict[str, Any]) -> bytes:
    """Render the 8D for one NCR (a NcrDetailOut as JSON) into .docx bytes."""
    doc = Document()
    page = doc.sections[0]
    page.page_width, page.page_height = Mm(210), Mm(297)
    page.left_margin = page.right_margin = Mm(18)
    page.top_margin = page.bottom_margin = Mm(16)
    for name, size in (("Normal", 10), ("Heading 1", 17), ("Heading 2", 12)):
        style = doc.styles[name]
        style.font.name, style.font.size = "Arial", Pt(size)
        if name != "Normal":
            style.font.color.rgb = RGBColor(0x1B, 0x1F, 0x2A)  # the PDF's ink
            fonts = style.element.rPr.rFonts  # the default template's theme font would win
            for attr in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
                fonts.attrib.pop(qn(f"w:{attr}"), None)
    doc.core_properties.title = f"8D report {ncr['number']}"
    doc.core_properties.author = "Ruveqalabs"
    zone = ncr["time_zone"]
    stamp = f"{plant_time(datetime.now(UTC), zone, year=True)} · times in {zone}"
    page.footer.paragraphs[0].text = f"{ncr['number']} · 8D report · generated {stamp}"

    doc.add_heading(_clean(f"8D report · {ncr['title']}"), level=1)
    _table(doc, [[k, v or "—"] for k, v in info_rows(ncr)], [40, 134])
    doc.add_heading("8D at a glance", level=2)
    _table(doc, [[k, v or "—"] for k, v in glance_rows(ncr)], [40, 134])

    report = ncr.get("report") or {}
    for key, title in SECTIONS.items():
        s = report.get(key) or {}
        doc.add_heading(f"{key}  {title}", level=2)
        if line := source_line(ncr, key):
            doc.add_paragraph().add_run(line).italic = True
        doc.add_paragraph(_clean(s.get("text") or "Not written."))
        if key == "D6" and (rows := _actions(ncr)):
            head = ["Kind", "Action", "Owner", "Due", "Check", "Result"]
            _table(doc, [head, *rows], [20, 46, 26, 22, 32, 28], head=True)

    causes = confirmed(ncr.get("findings"))
    if causes:
        doc.add_heading("Evidence behind the confirmed causes", level=2)
        for f in causes:
            rows = [[f"{f['id']} · {f['label']}", how_known(f, ncr["time_zone"])]]
            rows += [
                [f"{e['id']} · {e['table']} row {e['source_row']}", e["summary"]]
                for e in f.get("evidence", [])
            ]
            _table(doc, rows, [50, 124])

    people = ncr.get("people") or {}
    doc.add_heading("Sign-off", level=2)
    sign = [
        [label, people.get(f"{key}_by") or "—", when(ncr.get(f"{key}_at"), ncr["time_zone"])]
        for label, key in (("Written", "submitted"), ("Approved", "approved"), ("Closed", "closed"))
    ]
    _table(doc, [["", "Name", "When"], *sign], [30, 80, 64], head=True)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
