"""Fills a customer's own 8D form: a Word file with {{fields}} where the answers go. A new form
needs the fields typed into it, not new code (docs/api/customer-form.md lists them all).

- `{{customer}}` is replaced where it stands and keeps the style of the text around it.
- A table row with `{{action.…}}`, `{{why.…}}` or `{{escape.…}}` repeats once per action or why.
- `{{photos.D2}}` becomes the photos of D2, each with its caption.
"""

from __future__ import annotations

import io
import re
from collections.abc import Iterator
from copy import deepcopy
from pathlib import Path
from typing import Any

from docx import Document
from docx.table import Table, _Row
from docx.text.paragraph import Paragraph

from app.modules.eightd.pdf import day, info_rows, photos_of, when, whys_of
from app.modules.eightd.service import SECTIONS
from app.modules.eightd.word import clean, picture

TEMPLATE = Path(__file__).parent / "forms" / "customer_8d.docx"
FIELD = re.compile(r"\{\{\s*([\w.]+)\s*\}\}")
NONE = "—"


def fields(ncr: dict[str, Any]) -> dict[str, str]:
    """Every single-value field, by the name a form uses."""
    info = dict(info_rows(ncr))
    report = ncr.get("report") or {}
    people = ncr.get("people") or {}
    zone = ncr["time_zone"]
    rng = ncr.get("containment") or {}
    back = next(v for k, v in info.items() if k.endswith("returned"))
    out: dict[str, Any] = {
        "ncr": ncr["number"],
        "title": ncr["title"],
        "customer": info["Customer"],
        "complaint": info["Complaint"],
        "part": info["Part"],
        "defect": ncr.get("defect_name") or info["Defect"],
        "plant": ncr.get("plant_name"),
        "line": info.get("Line") or info.get("Machine"),
        "opened": info["Opened"],
        "due": day(ncr["due_on"]) if ncr.get("due_on") else None,
        "returned": back,
        "suspect": f"{rng['parts']:,}" if rng.get("parts") else None,
    }
    for key in SECTIONS:
        s = report.get(key) or {}
        out[key] = s.get("body") or s.get("text")
    for label, key in (("written", "submitted"), ("approved", "approved"), ("closed", "closed")):
        out[f"{label}_by"] = people.get(f"{key}_by")
        out[f"{label}_on"] = when(ncr.get(f"{key}_at"), zone)
    return {k: clean(v or NONE) for k, v in out.items()}


def rows(ncr: dict[str, Any]) -> dict[str, list[dict[str, str]]]:
    """The fields of repeating table rows: one dict per row."""
    d4 = (ncr.get("report") or {}).get("D4") or {}
    zone = ncr["time_zone"]

    def chain(part: str) -> list[dict[str, str]]:
        return [
            {"n": str(i), "why": w["why"], "because": w["because"]}
            for i, w in enumerate(whys_of(d4, part), start=1)
        ]

    actions = [
        {
            "n": str(i),
            "kind": a["kind"].capitalize(),
            "title": a["title"],
            "owner": a["owner"],
            "due": day(a["due_on"]),
            "check": a.get("check") or NONE,
            "result": (a.get("evidence") or "Done") if a["status"] == "done" else "Open",
            "done": when(a.get("done_at"), zone),
        }
        for i, a in enumerate(ncr.get("actions") or [], start=1)
    ]
    return {"why": chain("occurrence"), "escape": chain("escape"), "action": actions}


def _tables(parent: Any) -> Iterator[Table]:
    for table in parent.tables:
        yield table
        for row in table.rows:
            for cell in row.cells:
                yield from _tables(cell)


def _paragraphs(parent: Any) -> Iterator[Paragraph]:
    yield from parent.paragraphs
    for table in _tables(parent):
        for row in table.rows:
            for cell in row.cells:
                yield from cell.paragraphs


def _write(para: Paragraph, values: dict[str, str]) -> None:
    """Replace the fields in one paragraph. Word may split a field over several runs, so the
    answer goes into the run where the field starts and the rest of the field is cut."""
    while m := next((m for m in FIELD.finditer(para.text) if m[1] in values), None):
        at, done = 0, False
        for run in para.runs:
            start, end = at, at + len(run.text)
            at = end
            if end <= m.start() or start >= m.end():
                continue
            text = run.text
            head = text[: max(0, m.start() - start)]
            tail = text[m.end() - start :] if m.end() < end else ""
            run.text = head + ("" if done else values[m[1]].replace("{{", "{ {")) + tail
            done = True
        if not done:  # the field is inside a link or a tracked change, which we can't write to
            return


def _repeat(table: Table, name: str, items: list[dict[str, str]]) -> None:
    for row in list(table.rows):
        text = " ".join(c.text for c in row.cells)
        used = {m for m in FIELD.findall(text) if m.startswith(f"{name}.")}
        if not used:
            continue
        # An empty list still prints one row, so the reader sees it was not forgotten.
        for item in items or [dict.fromkeys((u.split(".", 1)[1] for u in used), NONE)]:
            copy = deepcopy(row._tr)
            row._tr.addprevious(copy)
            values = {f"{name}.{k}": clean(v) for k, v in item.items()}
            for cell in _Row(copy, table).cells:
                for para in cell.paragraphs:
                    _write(para, values)
        row._tr.getparent().remove(row._tr)


def _photos(para: Paragraph, ncr: dict[str, Any], pictures: dict[str, bytes]) -> None:
    m = re.fullmatch(r"\{\{\s*photos\.(D\d)\s*\}\}", para.text.strip())
    if not m:
        return
    size = para.runs[0].font.size
    for run in para.runs:
        run.text = ""
    for i, p in enumerate(photos_of(ncr, m[1])):
        run = para.add_run()
        if i:
            run.add_break()
        data = pictures.get(p["id"])
        if data:
            picture(run, p, data, (80, 65))
            run.add_break()
        caption = p["caption"] if data else f"Photo missing: {p['caption']}"
        para.add_run(clean(caption)).font.size = size


def build(
    ncr: dict[str, Any], pictures: dict[str, bytes] | None = None, template: bytes | None = None
) -> bytes:
    """Fill the form for one NCR (a NcrDetailOut as JSON)."""
    doc = Document(io.BytesIO(template or TEMPLATE.read_bytes()))
    parents: list[Any] = [doc]
    for s in doc.sections:
        parents += [s.header, s.footer]
    values, lists = fields(ncr), rows(ncr)
    for parent in parents:
        for table in list(_tables(parent)):
            for name, items in lists.items():
                _repeat(table, name, items)
        for para in list(_paragraphs(parent)):
            _photos(para, ncr, pictures or {})
            _write(para, values)
    doc.core_properties.title = f"8D report {ncr['number']}"
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
