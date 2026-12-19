"""Writes the generic customer 8D form (app/modules/eightd/forms/customer_8d.docx).

No customer has given us their form yet, so this one has the usual boxes of an automotive 8D.
Run after changing it: uv run python -m scripts.make_customer_form
"""

from typing import Any

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt

from app.modules.eightd.form import TEMPLATE

WIDTH = 178


def shade(cell: Any, fill: str) -> None:
    el = OxmlElement("w:shd")
    el.set(qn("w:val"), "clear")
    el.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(el)


def write(cell: Any, text: str, *, bold: bool = False, size: float = 9) -> None:
    for i, line in enumerate(text.split("\n")):
        para = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        para.paragraph_format.space_before = para.paragraph_format.space_after = Pt(2)
        run = para.add_run(line)
        run.bold, run.font.size = bold, Pt(size)


def grid(doc: Any, rows: list[list[str]], widths: list[int], *, labels: str) -> None:
    """`labels`: "top" shades the first row, "side" every other cell, "" none."""
    t = doc.add_table(rows=0, cols=len(widths), style="Table Grid")
    t.autofit = False
    for column, width in zip(t.columns, widths, strict=True):
        column.width = Mm(width)  # Word reads the cells' widths, other viewers the columns'
    for r, values in enumerate(rows):
        row = t.add_row()
        for c, (value, width) in enumerate(zip(values, widths, strict=True)):
            cell = row.cells[c]
            cell.width = Mm(width)
            label = (labels == "top" and r == 0) or (labels == "side" and c % 2 == 0)
            write(cell, value, bold=label, size=8 if label else 9)
            if label:
                shade(cell, "EEF1F6")


def bar(doc: Any, text: str) -> None:
    t = doc.add_table(rows=1, cols=1, style="Table Grid")
    t.autofit = False
    t.columns[0].width = Mm(WIDTH)
    cell = t.rows[0].cells[0]
    cell.width = Mm(WIDTH)
    write(cell, text, bold=True, size=10)
    cell.paragraphs[0].paragraph_format.keep_with_next = True
    shade(cell, "D5DCE8")


def gap(doc: Any) -> None:
    para = doc.add_paragraph()  # without it Word joins two tables into one
    para.paragraph_format.space_after = Pt(0)
    para.paragraph_format.line_spacing = Pt(6)


def main() -> None:
    doc = Document()
    page = doc.sections[0]
    page.page_width, page.page_height = Mm(210), Mm(297)
    page.left_margin = page.right_margin = Mm(16)
    page.top_margin = page.bottom_margin = Mm(14)
    doc.styles["Normal"].font.name = "Arial"
    doc.core_properties.author = "Ruveqalabs"
    page.footer.paragraphs[0].add_run("{{ncr}} · {{customer}} · {{complaint}}").font.size = Pt(8)

    head = doc.add_paragraph()
    run = head.add_run("8D Report")
    run.bold, run.font.size = True, Pt(18)
    grid(
        doc,
        [
            ["Customer", "{{customer}}", "Complaint no.", "{{complaint}}"],
            ["Supplier plant", "{{plant}}", "Supplier ref.", "{{ncr}}"],
            ["Part no.", "{{part}}", "Line or machine", "{{line}}"],
            ["Defect", "{{defect}}", "Opened", "{{opened}}"],
            ["8D due", "{{due}}", "8D approved", "{{approved_on}}"],
            ["Quantity returned", "{{returned}}", "Suspect quantity", "{{suspect}}"],
        ],
        [32, 57, 32, 57],
        labels="side",
    )
    for title, body in (
        ("D1  Team", "{{D1}}"),
        ("D2  Problem description", "{{D2}}\n{{photos.D2}}"),
        ("D3  Interim containment", "{{D3}}\n{{photos.D3}}"),
        ("D4  Root cause", "{{D4}}\n{{photos.D4}}"),
    ):
        gap(doc)
        bar(doc, title)
        grid(doc, [[body]], [WIDTH], labels="")
    for title, name in (
        ("5-Why: why it happened", "why"),
        ("5-Why: why it wasn't caught", "escape"),
    ):
        gap(doc)
        grid(
            doc,
            [["", title, "Because"], [f"{{{{{name}.{f}}}}}" for f in ("n", "why", "because")]],
            [10, 70, 98],
            labels="top",
        )
    gap(doc)
    bar(doc, "D5  Chosen corrective actions")
    grid(
        doc,
        [
            ["", "Action", "Type", "Responsible", "Due"],
            [f"{{{{action.{f}}}}}" for f in ("n", "title", "kind", "owner", "due")],
        ],
        [10, 80, 26, 36, 26],
        labels="top",
    )
    gap(doc)
    bar(doc, "D6  Implemented and verified")
    grid(
        doc,
        [
            ["", "Check", "Result", "Done"],
            [f"{{{{action.{f}}}}}" for f in ("n", "check", "result", "done")],
        ],
        [10, 66, 66, 36],
        labels="top",
    )
    grid(doc, [["{{photos.D6}}"]], [WIDTH], labels="")
    for title, body in (("D7  Prevent recurrence", "{{D7}}"), ("D8  Closure", "{{D8}}")):
        gap(doc)
        bar(doc, title)
        grid(doc, [[body]], [WIDTH], labels="")
    gap(doc)
    grid(
        doc,
        [
            ["", "Name", "Date"],
            ["Written by", "{{written_by}}", "{{written_on}}"],
            ["Approved by", "{{approved_by}}", "{{approved_on}}"],
            ["Closed by", "{{closed_by}}", "{{closed_on}}"],
        ],
        [34, 84, 60],
        labels="top",
    )
    TEMPLATE.parent.mkdir(exist_ok=True)
    doc.save(str(TEMPLATE))


if __name__ == "__main__":
    main()
