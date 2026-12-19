"""The 8D report as a PDF, built from the NCR detail (the same JSON the web report reads).

Layout (simple for the QE, familiar to a customer's supplier-quality engineer):
1. Header: NCR, customer, complaint, part, line, defect, dates.
2. "8D at a glance": the problem, how it was contained, why it happened, why it wasn't caught,
   actions and their state. One box a reader can stop at.
3. D1-D8 in order, each with where its text came from (person, AI draft checked by a person,
   containment data). D5/D6 carry the actions table with owner, due date and verification.
4. Evidence: the plant rows behind each confirmed cause (traceability for the customer audit).
5. Sign-off: written, approved, closed, by whom and when.
"""

from __future__ import annotations

import io
from datetime import UTC, datetime
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.core.times import plant_time
from app.modules.eightd.service import PARTS, SECTIONS, WHY_PARTS, facts, how_known

INK = colors.HexColor("#1B1F2A")
MUTED = colors.HexColor("#5B6273")
LINE = colors.HexColor("#D9DDE5")
WASH = colors.HexColor("#F3F5F9")
ACCENT = colors.HexColor("#2F55D4")

SOURCE = {
    "ai": "AI draft, accepted by the QE",
    "ai_edited": "AI draft, edited by the QE",
    "person": "Written by the QE",
    "code": "From the containment record",
    "actions": "From the actions list",
}


def source_line(ncr: dict[str, Any], key: str) -> str | None:
    """Where a section's text came from, and whether its facts were typed. Shared with Word."""
    source = SOURCE.get(((ncr.get("report") or {}).get(key) or {}).get("source", ""))
    who = (ncr.get("entered_by") or {}).get(key)
    typed = None if who is None else f"facts entered by hand{f' by {who}' if who else ''}"
    return " · ".join(x for x in (source, typed) if x) or None


def _style(name: str, **kw: Any) -> ParagraphStyle:
    base: dict[str, Any] = {
        "fontName": "Helvetica",
        "fontSize": 9.5,
        "leading": 13,
        "textColor": INK,
        "alignment": TA_LEFT,
    }
    return ParagraphStyle(name, **(base | kw))


BODY = _style("body")
SMALL = _style("small", fontSize=8, leading=10.5, textColor=MUTED)
LABEL = _style("label", fontName="Helvetica-Bold", fontSize=8, leading=10.5, textColor=MUTED)
LABEL_NEXT = _style(  # never left alone at the foot of a page
    "labelnext",
    fontName="Helvetica-Bold",
    fontSize=8,
    leading=10.5,
    textColor=MUTED,
    keepWithNext=1,
)
TITLE = _style("title", fontName="Helvetica-Bold", fontSize=17, leading=21)
H2 = _style("h2", fontName="Helvetica-Bold", fontSize=11.5, leading=15, spaceBefore=10)
CELL = _style("cell", fontSize=8.5, leading=11)
CELL_B = _style("cellb", fontName="Helvetica-Bold", fontSize=8.5, leading=11)


def _p(text: str | None, style: ParagraphStyle = BODY) -> Paragraph:
    return Paragraph(escape(text or "—").replace("\n", "<br/>"), style)


def when(iso: str | None, time_zone: str) -> str:
    return plant_time(iso, time_zone, year=True) if iso else "—"


def day(iso: str | None) -> str:
    return datetime.fromisoformat(iso).strftime("%-d %b %Y") if iso else "—"


def _grid(rows: list[list[Any]], widths: list[float], *, head: bool = False) -> Table:
    t = Table(rows, colWidths=widths, hAlign="LEFT")
    style: list[Any] = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    if head:
        style += [("BACKGROUND", (0, 0), (-1, 0), WASH), ("LINEBELOW", (0, 0), (-1, 0), 0.8, MUTED)]
    t.setStyle(TableStyle(style))
    return t


def _first_sentences(text: str | None, n: int = 2) -> str | None:
    if not text:
        return None
    parts = text.replace("\n", " ").split(". ")
    out = ". ".join(parts[:n]).strip()
    return out if out.endswith(".") else out + "."


def confirmed(findings: dict[str, Any] | None, group: str | None = None) -> list[dict[str, Any]]:
    return [
        f
        for f in (findings or {}).get("factors", [])
        if f.get("decision") == "confirmed" and group in (None, f.get("group"))
    ]


def info_rows(ncr: dict[str, Any]) -> list[tuple[str, str | None]]:
    """The header facts, shared by the PDF and the Word file."""
    machines = {(f.get("change") or {}).get("equipment_id") for f in confirmed(ncr.get("findings"))}
    place = ("Machine", ", ".join(sorted(m for m in machines if m)) or None)
    lots = ncr.get("unit_kind") == "lot"
    units = ncr.get("units") or []
    returned = str(ncr.get("returned", len(ncr.get("serials") or [])))
    if lots and units and not all(u.get("pieces") for u in units):  # nobody counted the pieces
        back = ("Lots returned", str(len(units)))
    else:
        back = ("Pieces returned" if lots else "Parts returned", returned)
    if not ncr.get("by_hand"):
        place = ("Line", ncr.get("line"))
    rows = [
        ("NCR", ncr["number"]),
        ("Customer", ncr.get("customer")),
        ("Complaint", ncr.get("complaint_ref")),
        ("Part", ncr.get("part_no")),
        place,
        ("Defect", ncr.get("defect_code") or None),
        ("Opened", when(ncr.get("created_at"), ncr["time_zone"])),
        back,
    ]
    return [r for r in rows if r != ("Line", None)]  # not every plant has lines


def _last_why(report: dict[str, Any], part: str) -> str | None:
    """Where the accepted 5-Why ends: the cause in the person's words, when no factor has it."""
    d4 = report.get("D4") or {}
    rows = whys_of(d4, part) if d4.get("accepted") else []
    return rows[-1]["because"] if rows else None


def glance_rows(ncr: dict[str, Any]) -> list[tuple[str, str | None]]:
    """The 8D at a glance, shared by the PDF and the Word file."""
    report = ncr.get("report") or {}
    f = facts(ncr)
    occ = confirmed(ncr.get("findings"), "occurrence")
    esc = confirmed(ncr.get("findings"), "escape")
    actions = ncr.get("actions") or []
    done = sum(1 for a in actions if a["status"] == "done")
    contained = " ".join(f[k] for k in ("N4", "N9", "N10") if k in f) or None
    return [
        ("Problem", _first_sentences((report.get("D2") or {}).get("text")) or f.get("N1")),
        ("Contained", contained),
        ("Why it happened", "; ".join(x["label"] for x in occ) or _last_why(report, "occurrence")),
        ("Why it wasn't caught", "; ".join(x["label"] for x in esc) or _last_why(report, "escape")),
        (
            "Actions",
            f"{done} of {len(actions)} done"
            + (": " + "; ".join(a["title"] for a in actions) if actions else ""),
        ),
        ("Status", ncr["status"].replace("_", " ").capitalize()),
    ]


def _glance(ncr: dict[str, Any]) -> Table:
    t = Table(
        [[_p(k, CELL_B), _p(v, CELL)] for k, v in glance_rows(ncr)],
        colWidths=[38 * mm, 136 * mm],
        hAlign="LEFT",
    )
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), WASH),
                ("BOX", (0, 0), (-1, -1), 0.8, ACCENT),
                ("LINEBELOW", (0, 0), (-1, -2), 0.3, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return t


def _actions(ncr: dict[str, Any]) -> Table | None:
    actions = ncr.get("actions") or []
    if not actions:
        return None
    head = [_p(h, LABEL) for h in ("Kind", "Action", "Owner", "Due", "Check · result")]
    rows = [
        [
            _p(a["kind"].capitalize(), CELL),
            _p(a["title"], CELL),
            _p(a["owner"], CELL),
            _p(day(a["due_on"]), CELL),
            _p(
                " · ".join(
                    x
                    for x in (a.get("check"), a["evidence"] if a["status"] == "done" else "Open")
                    if x
                ),
                CELL,
            ),
        ]
        for a in actions
    ]
    return _grid([head, *rows], [20 * mm, 58 * mm, 26 * mm, 22 * mm, 48 * mm], head=True)


def _evidence(ncr: dict[str, Any]) -> list[Any]:
    out: list[Any] = []
    for f in confirmed(ncr.get("findings")):
        rows = [[_p(f"{f['id']} · {f['label']}", CELL_B), _p(how_known(f, ncr["time_zone"]), CELL)]]
        rows += [
            [_p(f"{e['id']} · {e['table']} row {e['source_row']}", SMALL), _p(e["summary"], SMALL)]
            for e in f.get("evidence", [])
        ]
        out.append(KeepTogether(_grid(rows, [50 * mm, 124 * mm])))
    return out


def photos_of(ncr: dict[str, Any], section: str) -> list[dict[str, Any]]:
    return [p for p in ncr.get("photos") or [] if p["section"] == section]


def fit(photo: dict[str, Any], width: float, height: float) -> tuple[float, float]:
    """The photo's size inside a box, in the box's unit."""
    scale = min(width / photo["width"], height / photo["height"])
    return photo["width"] * scale, photo["height"] * scale


def whys_of(section: dict[str, Any], part: str) -> list[dict[str, Any]]:
    return [w for w in section.get("whys") or [] if w["part"] == part]


def _photos(ncr: dict[str, Any], section: str, pictures: dict[str, bytes]) -> list[Any]:
    """The section's photos, two to a row, each over its caption."""
    cells: list[list[Any]] = []
    for p in photos_of(ncr, section):
        data = pictures.get(p["id"])
        if data is None:
            cells.append([_p(f"Photo missing: {p['caption']}", SMALL)])
            continue
        w, h = fit(p, 82 * mm, 70 * mm)
        image = Image(io.BytesIO(data), width=w, height=h, hAlign="LEFT")
        cells.append([image, Spacer(1, 3), _p(p["caption"], SMALL)])
    rows = [
        [*cells[i : i + 2], *([""] * (2 - len(cells[i : i + 2])))] for i in range(0, len(cells), 2)
    ]
    if not rows:
        return []
    t = Table(rows, colWidths=[87 * mm, 87 * mm], hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return [t]


def _whys(section: dict[str, Any]) -> list[Any]:
    out: list[Any] = []
    for part in WHY_PARTS:
        rows = whys_of(section, part)
        if rows:
            head = [_p(h, LABEL) for h in (" ", "Why?", "Because")]
            body = [
                [_p(str(i), CELL_B), _p(w["why"], CELL), _p(w["because"], CELL)]
                for i, w in enumerate(rows, start=1)
            ]
            widths = [8 * mm, 66 * mm, 100 * mm]
            out += [
                Spacer(1, 6),
                _p(f"5-Why: {PARTS[part].lower()}", LABEL_NEXT),
                _grid([head, *body], widths, head=True),
            ]
    return out


def build(ncr: dict[str, Any], pictures: dict[str, bytes] | None = None) -> bytes:
    """Render the 8D for one NCR (a NcrDetailOut as JSON) into PDF bytes. `pictures`: the JPEG
    of each photo, by photo id."""
    buf = io.BytesIO()
    zone = ncr["time_zone"]
    stamp = f"{plant_time(datetime.now(UTC), zone, year=True)} · times in {zone}"

    def footer(canvas: Any, doc: Any) -> None:
        canvas.saveState()
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(18 * mm, 10 * mm, f"{ncr['number']} · 8D report · generated {stamp}")
        canvas.drawRightString(192 * mm, 10 * mm, f"Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=18 * mm,
        title=f"8D report {ncr['number']}",
        author="Ruveqalabs",
    )
    cells = [[_p(k, LABEL), _p(v, CELL)] for k, v in info_rows(ncr)]
    if len(cells) % 2:
        cells.append([_p("", LABEL), _p("", CELL)])
    pairs = [cells[i] + cells[i + 1] for i in range(0, len(cells), 2)]
    story: list[Any] = [
        _p("8D REPORT", LABEL),
        _p(ncr["title"], TITLE),
        Spacer(1, 4),
        _grid(pairs, [24 * mm, 63 * mm, 24 * mm, 63 * mm]),
        Spacer(1, 10),
        _p("8D at a glance", H2),
        Spacer(1, 3),
        _glance(ncr),
    ]
    report = ncr.get("report") or {}
    for key, title in SECTIONS.items():
        s = report.get(key) or {}
        block: list[Any] = [_p(f"{key}  {title}", H2)]
        if line := source_line(ncr, key):
            block.append(_p(line, SMALL))
        block.append(Spacer(1, 3))
        said = s.get("body") or s.get("text")  # D4's 5-Why gets its own tables
        block.append(_p(said or "Not written.", BODY if said else SMALL))
        story.append(KeepTogether(block[:3]) if len(block) > 3 else KeepTogether(block))
        if len(block) > 3:
            story.extend(block[3:])
        story += _whys(s)
        story += _photos(ncr, key, pictures or {})
        if key == "D5" and (t := _actions(ncr)):
            story += [Spacer(1, 6), _p("Actions and how each was verified", LABEL_NEXT), t]
    ev = _evidence(ncr)
    if ev:
        story += [_p("Evidence behind the confirmed causes", H2), Spacer(1, 3), *ev]
    people = ncr.get("people") or {}
    sign = [
        [_p(h, LABEL) for h in (" ", "Name", "When")],
        [
            _p("Written", CELL_B),
            _p(people.get("submitted_by"), CELL),
            _p(when(ncr.get("submitted_at"), ncr["time_zone"]), CELL),
        ],
        [
            _p("Approved", CELL_B),
            _p(people.get("approved_by"), CELL),
            _p(when(ncr.get("approved_at"), ncr["time_zone"]), CELL),
        ],
        [
            _p("Closed", CELL_B),
            _p(people.get("closed_by"), CELL),
            _p(when(ncr.get("closed_at"), ncr["time_zone"]), CELL),
        ],
    ]
    story += [
        KeepTogether(
            [_p("Sign-off", H2), Spacer(1, 3), _grid(sign, [30 * mm, 80 * mm, 64 * mm], head=True)]
        )
    ]
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    return buf.getvalue()
