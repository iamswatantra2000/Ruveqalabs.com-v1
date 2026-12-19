"""The photo cleaner and the form filler, without a database."""

import io

import pytest
from docx import Document
from PIL import Image

from app.core.errors import AppError
from app.modules.eightd import form
from app.modules.eightd import service as eightd
from app.modules.ncr.photos import LONGEST_SIDE, clean

NCR = {
    "number": "NCR-X-1",
    "title": "Crack",
    "customer": "OEM-A {{ncr}}",
    "status": "approved",
    "time_zone": "Asia/Kolkata",
    "created_at": "2026-12-01T04:30:00Z",
    "returned": 3,
    "plant_name": "Plant X",
    "report": {"D2": {"text": "A crack\x0b at the flange."}},
    "actions": [],
}


def _jpeg(size: tuple[int, int] = (40, 30), **kw: object) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, "red").save(buf, "JPEG", **kw)
    return buf.getvalue()


def test_a_photo_loses_its_location_and_stands_upright() -> None:
    exif = Image.Exif()
    exif[0x0112] = 6  # taken with the phone on its side
    exif[0x010F] = "PhoneMaker"
    exif.get_ifd(0x8825)[1] = "N"  # GPS
    got = clean(_jpeg(exif=exif) + b"<script>trailing</script>")
    assert (got.width, got.height) == (30, 40)
    img = Image.open(io.BytesIO(got.data))
    assert not dict(img.getexif()) and b"PhoneMaker" not in got.data and b"script" not in got.data


def test_a_big_photo_shrinks_and_a_see_through_one_turns_white() -> None:
    assert max(clean(_jpeg((4000, 1000))).width, 0) == LONGEST_SIDE
    buf = io.BytesIO()
    Image.new("RGBA", (10, 10), (0, 0, 0, 0)).save(buf, "PNG")
    assert Image.open(io.BytesIO(clean(buf.getvalue()).data)).getpixel((5, 5)) == (255, 255, 255)


@pytest.mark.parametrize(
    "data", [b"", b"%PDF-1.7", b"<svg/>", _jpeg()[:200], b"GIF89a" + b"0" * 50]
)
def test_anything_else_is_refused(data: bytes) -> None:
    with pytest.raises(AppError) as e:
        clean(data)
    assert e.value.code == "not_a_photo"


def test_a_field_split_over_runs_is_filled_and_keeps_its_style() -> None:
    doc = Document()
    para = doc.add_paragraph("For ")
    for part in ("{{cust", "omer", "}}"):
        para.add_run(part).bold = True
    para.add_run(" and {{ unknown_field }}")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text, table.rows[0].cells[1].text = "{{action.title}}", "{{D2}}"
    buf = io.BytesIO()
    doc.save(buf)
    out = Document(io.BytesIO(form.build(NCR, template=buf.getvalue())))
    # What the customer is called is text, never a field; a field we don't know stays visible.
    assert out.paragraphs[0].text == "For OEM-A { {ncr}} and {{ unknown_field }}"
    assert out.paragraphs[0].runs[1].bold
    assert [c.text for c in out.tables[0].rows[0].cells] == ["—", "A crack at the flange."]


def test_the_committed_form_has_no_field_we_cannot_fill() -> None:
    doc = Document(str(form.TEMPLATE))
    text = " ".join(p.text for p in form._paragraphs(doc))
    known = set(form.fields(NCR)) | {f"photos.{d}" for d in ("D2", "D3", "D4", "D6")}
    known |= {f"{w}.{f}" for w in ("why", "escape") for f in ("n", "why", "because")}
    known |= {
        f"action.{f}" for f in ("n", "kind", "title", "owner", "due", "check", "result", "done")
    }
    assert set(form.FIELD.findall(text)) <= known


def test_an_older_draft_gives_up_its_whys_but_a_persons_text_stays_whole() -> None:
    sentences = [{"part": "occurrence", "text": "The die was soft.", "cites": ["F1"]}]
    whys = [{"part": "occurrence", "why": "Why?", "because": "Soft.", "cites": ["F1"]}]
    draft = {"source": "ai", "text": "old", "sentences": sentences, "whys": whys}
    assert eightd.split(draft) == ("Why it happened\nThe die was soft.", whys)
    assert eightd.split({**draft, "source": "ai_edited", "text": "Mine."}) == ("Mine.", [])
