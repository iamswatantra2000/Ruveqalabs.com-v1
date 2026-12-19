"""Step 7: photos, an editable 5-Why and the customer's Word form, over HTTP."""

import io
from typing import Any

import psycopg
import pytest
from docx import Document
from fastapi.testclient import TestClient
from PIL import Image

from app.modules.eightd import form
from tests.helpers import Seeded
from tests.integration.test_containment import _add_user, _sign_in
from tests.integration.test_import_columns import plant  # noqa: F401 - fixture
from tests.integration.test_imports import a, b, client  # noqa: F401 - fixtures
from tests.integration.test_lot_plant import DEMO, KEY
from tests.integration.test_lots_and_machines import SAID, _load, _raise
from tests.integration.test_ncr_flow import _ai, _ok

WHYS = [
    {"part": "occurrence", "why": "Why did it fill short?", "because": "The gate was worn."},
    {"part": "occurrence", "why": "Why was it worn?", "because": "M-14 was fitted unchecked."},
    {"part": "escape", "why": "Why did it pass?", "because": "Only the first shot is weighed."},
]


def _photo(colour: str = "red") -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (640, 480), colour).save(buf, "PNG")
    return buf.getvalue()


def _add(
    client: TestClient,  # noqa: F811
    url: str,
    section: str,
    caption: str,
    data: bytes | None = None,
) -> Any:
    return client.post(
        f"{url}/photos",
        data={"section": section, "caption": caption},
        files={"file": ("x.png", data or _photo())},
    )


def _drafting(client: TestClient, t: Seeded) -> str:  # noqa: F811
    said = SAID | {
        "MT_ACT": ("measurement", "Melt temperature", "°C"),
        "RSN": ("defect", None, None),
    }
    _load(client, t, (DEMO / "lots.csv").read_text(), "lots.csv", **said)
    changes = (DEMO / "mould_changes.csv").read_text()
    _load(client, t, changes, "mould_changes.csv", By=("operator", None, None))
    url: str = _raise(client, t, serials=KEY["returned"], defect_code="SN-03", customer="OEM-B")
    _ok(client.post(f"{url}/containment", json={}))
    for i, f in enumerate(_ok(client.post(f"{url}/findings"))["findings"]["factors"]):
        say = {"decision": "confirmed" if i == 0 else "dismissed"}
        _ok(client.post(f"{url}/findings/{f['id']}/decision", json=say))
    _ok(client.post(f"{url}/causes/confirm"))
    return url


def _words(data: bytes) -> tuple[str, int]:
    doc = Document(io.BytesIO(data))
    return "\n".join(p.text for p in form._paragraphs(doc)), len(doc.inline_shapes)


def test_the_8d_goes_out_in_the_customers_form(
    client: TestClient,  # noqa: F811
    plant: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _ai(monkeypatch, "fake")
    head = _add_user(owner, plant, "quality_head", "QH01")
    supervisor = _add_user(owner, plant, "production_supervisor", "SV04")
    url = _drafting(client, plant)
    for i, d in enumerate(("D2", "D3", "D4")):
        r = _add(client, url, d, f"Photo in {d}", _photo(("red", "green", "blue")[i]))
        assert r.status_code == 201 and len(r.json()["photos"]) == i + 1, r.text
    assert _add(client, url, "D6", "Too early").json()["error"]["code"] == "wrong_step"
    assert (
        _add(client, url, "D2", "No picture", b"%PDF-1.7").json()["error"]["code"] == "not_a_photo"
    )
    assert _add(client, url, "D1", "No such place").status_code == 422

    pic = r.json()["photos"][0]
    got = client.get(f"{url}/photos/{pic['id']}")
    assert got.headers["content-type"] == "image/jpeg" and got.content.startswith(b"\xff\xd8")
    assert got.headers["cache-control"].startswith("private")

    # 5-Why: the AI's row keeps its source, and a person's row has none.
    _ok(client.post(f"{url}/report/D2/draft"))
    _ok(client.put(f"{url}/report/D2", json={"accept": True}))
    d4 = _ok(client.post(f"{url}/report/D4/draft"))["report"]["D4"]
    (ai_row,) = d4["whys"]
    assert ai_row["cites"]
    mine = [{k: ai_row[k] for k in ("part", "why", "because")}, *WHYS]
    saved = _ok(client.put(f"{url}/report/D4", json={"whys": mine, "accept": True}))["report"]["D4"]
    assert [bool(w["cites"]) for w in saved["whys"]] == [True, False, False, False]
    assert saved["source"] == "ai_edited" and saved["body"] == d4["body"]
    assert "3. Why was it worn? M-14 was fitted unchecked." in saved["text"]
    # Changing the words leaves the 5-Why alone, and the other way round.
    saved = _ok(
        client.put(f"{url}/report/D4", json={"text": "The gate was worn.", "accept": True})
    )["report"]["D4"]
    assert len(saved["whys"]) == 4 and saved["body"] == "The gate was worn."
    assert client.put(f"{url}/report/D2", json={"whys": WHYS}).status_code == 422
    too_short = [{"part": "escape", "why": "Why?", "because": ""}]
    assert client.put(f"{url}/report/D4", json={"whys": too_short}).status_code == 422

    for d in ("D1", "D7", "D8"):
        _ok(client.put(f"{url}/report/{d}", json={"text": f"{d} by hand."}))
    acts = [("Repair M-14", "Toolroom"), ("Weigh every tenth shot", "Moulding lead")]
    for title, who in acts:
        action = {"kind": "corrective", "title": title, "owner": who, "due_on": "2026-12-20"}
        detail = _ok(client.post(f"{url}/actions", json=action | {"check": "First 500 pieces"}))
    _ok(client.post(f"{url}/submit"))
    assert _add(client, url, "D2", "Too late").json()["error"]["code"] == "wrong_step"
    assert client.delete(f"{url}/photos/{pic['id']}").json()["error"]["code"] == "wrong_step"

    _sign_in(client, supervisor)  # can see the NCR, but not change the 8D
    assert client.get(f"{url}/photos/{pic['id']}").status_code == 200
    assert _add(client, url, "D6", "Not theirs").status_code == 403
    _sign_in(client, b.email)  # another company
    assert client.get(f"{url}/photos/{pic['id']}").status_code == 404
    assert client.get(f"{url}/customer-form.docx").status_code == 404

    _sign_in(client, head)
    _ok(client.post(f"{url}/review", json={"approve": True}))
    assert _add(client, url, "D6", "The repaired gate", _photo("white")).status_code == 201
    for x in detail["actions"]:
        _ok(client.post(f"{url}/actions/{x['id']}/done", json={"evidence": "500 of 500 clean"}))

    text, pictures = _words(client.get(f"{url}/customer-form.docx").content)
    assert pictures == 4 and "{{" not in text
    for want in (
        "OEM-B",
        f"{KEY['range']['pieces']:,}",
        "The gate was worn.",
        "Photo in D3",
        "The repaired gate",
        "Toolroom",
        "500 of 500 clean",
        *(x for act in acts for x in act),
        *(w["because"] for w in WHYS),
    ):
        assert want in text, want
    word, pictures = _words(client.get(f"{url}/report.docx").content)
    assert pictures == 4
    assert "Not given" not in text + word + str(client.get(url).json()["report"])
    assert client.get(url).json()["line"] is None  # this plant's files name no line
    small = client.get(f"{url}/report.pdf").content
    assert small.startswith(b"%PDF") and small.count(b"/Subtype /Image") == 4
    said = [i["action"] for i in client.get(f"{url}/history").json()["items"]]
    assert said.count("ncr.photo_added") == 4


def test_photos_can_be_removed_and_are_capped(
    client: TestClient,  # noqa: F811
    plant: Seeded,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _ai(monkeypatch, "")  # the 5-Why works without AI
    url = _drafting(client, plant)
    store = client.app.state.store  # type: ignore[attr-defined]
    before = len(store.objects)
    for i in range(12):
        assert _add(client, url, "D2", f"Photo {i}").status_code == 201
    assert _add(client, url, "D2", "One more").json()["error"]["code"] == "photos_full"
    assert len(store.objects) == before + 12  # the refused one left nothing behind
    first, second, *_ = _ok(client.get(url))["photos"]
    assert len(_ok(client.delete(f"{url}/photos/{first['id']}"))["photos"]) == 11
    assert len(store.objects) == before + 11
    assert client.get(f"{url}/photos/{first['id']}").status_code == 404

    store.objects.pop(next(k for k in store.objects if second["id"] in k))  # storage lost one
    text, _ = _words(client.get(f"{url}/report.docx").content)
    assert "Photo missing: Photo 1" in text
    assert client.get(f"{url}/report.pdf").status_code == 200

    body = {"text": "The gate was worn.", "whys": WHYS}
    d4 = _ok(client.put(f"{url}/report/D4", json=body))["report"]["D4"]
    assert d4["source"] == "person" and d4["accepted"] and len(d4["whys"]) == 3
