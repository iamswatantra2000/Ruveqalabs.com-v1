"""The whole NCR and 8D over HTTP, as a plant runs it: save a draft, finish it, contain, find the
cause, write all eight sections, get it returned and approved, do the fixes, close, export."""

import io
from typing import Any

import psycopg
import pytest
from docx import Document
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.modules.ai_gateway import service as ai
from tests.demo_data import BROKEN, WEEK47_FIXED, answer_key, needs_generated
from tests.helpers import Seeded, set_context
from tests.integration.test_containment import (  # noqa: F401 - fixtures
    _actions,
    _add_user,
    _form,
    _load,
    _sign_in,
    a,
    b,
    client,
)


def _ok(resp: Any) -> dict[str, Any]:
    assert resp.status_code in (200, 201), resp.text
    body: dict[str, Any] = resp.json()
    return body


def _code(resp: Any) -> tuple[int, str]:
    return resp.status_code, resp.json()["error"]["code"]


def _edit(serials: list[str], **over: Any) -> dict[str, Any]:
    base = {"title": "Cracked BRK-220", "customer": "OEM-A", "complaint_ref": "CC-2026-118"}
    return {**base, "defect_code": "CRK-01", "serials": serials, **over}


def _ai(monkeypatch: pytest.MonkeyPatch, provider: str) -> None:
    settings = Settings(llm_provider=provider, llm_api_key=None)
    monkeypatch.setattr(ai, "get_settings", lambda: settings)


@needs_generated
@pytest.mark.parametrize("provider", ["", "fake"])
def test_draft_to_closed(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
    monkeypatch: pytest.MonkeyPatch,
    provider: str,
) -> None:
    _ai(monkeypatch, provider)
    returned = [r["serial"] for r in answer_key()["returned"]]
    head = _add_user(owner, a, "quality_head", "QH01")
    supervisor = _add_user(owner, a, "production_supervisor", "SV04")
    _sign_in(client, a.email)
    _load(client, a, WEEK47_FIXED)

    # A draft with a typo can be saved, corrected and then investigated.
    draft = _ok(client.post("/ncrs", json=_form(a, ["BRK220-TYPO"], investigate=False)))
    url = f"/ncrs/{draft['id']}"
    bad = client.put(url, json=_edit(["BRK220-TYPO"], investigate=True))
    assert _code(bad) == (422, "unknown_serials")
    assert client.get(url).json()["status"] == "draft"
    assert _code(client.put(url, json=_edit([], investigate=True))) == (422, "serials_required")
    started = _ok(client.put(url, json=_edit(returned, investigate=True)))
    assert (started["status"], started["returned"]) == ("investigating", 14)
    assert (started["line"], started["part_no"]) == ("L3", "BRK-220")
    # Same number: it is the same NCR.
    assert started["number"] == draft["number"]

    contained = _ok(client.post(f"{url}/containment", json={}))
    assert _code(client.put(url, json=_edit(returned[:2]))) == (409, "wrong_step")

    # Find cause.
    found = _ok(client.post(f"{url}/findings"))["findings"]["factors"]
    assert "ML-8815" not in " ".join(f["label"] for f in found)
    assert _code(client.post(f"{url}/causes/confirm")) == (409, "no_cause")
    for f in found:
        _ok(client.post(f"{url}/findings/{f['id']}/decision", json={"decision": "confirmed"}))
    writing = _ok(client.post(f"{url}/causes/confirm"))
    assert writing["status"] == "drafting" and writing["ai_available"] is bool(provider)
    assert "0 of 3 done" in writing["report"]["D3"]["text"]

    # A floor tick moves D3 with it.
    sort = [t["id"] for t in contained["tasks"] if t["kind"] == "sort"]
    _sign_in(client, supervisor)
    _ok(client.post(f"/containment-tasks/{sort[0]}/done", json={}))
    _sign_in(client, a.email)
    assert "1 of 3 done" in client.get(url).json()["report"]["D3"]["text"]

    # Write 8D.
    assert _code(client.post(f"{url}/submit")) == (409, "sections_missing")
    for d in ("D2", "D4"):
        if provider:
            s = _ok(client.post(f"{url}/report/{d}/draft"))["report"][d]
            assert s["source"] == "ai" and s["sentences"] and not s["accepted"]
            assert all(x["cites"] for x in s["sentences"])
        else:
            assert _code(client.post(f"{url}/report/{d}/draft")) == (503, "ai_unavailable")
            _ok(client.put(f"{url}/report/{d}", json={"text": f"{d} by hand."}))
    for d in ("D1", "D7", "D8"):
        _ok(client.put(f"{url}/report/{d}", json={"text": f"{d} by hand."}))
    assert client.put(f"{url}/report/D5", json={"text": "x"}).status_code == 409
    action = {
        "kind": "corrective",
        "title": "Press force alarm at 195 kN",
        "owner": "Maintenance",
        "due_on": "2026-12-20",
        "check": "First 500 parts in limit",
    }
    _ok(client.post(f"{url}/actions", json=action))
    if provider:
        assert _code(client.post(f"{url}/submit")) == (409, "not_accepted")
        for d in ("D2", "D4"):
            _ok(client.put(f"{url}/report/{d}", json={"accept": True}))
    assert _ok(client.post(f"{url}/submit"))["status"] == "in_review"

    # The author can't approve; the quality head returns it, then approves.
    assert client.post(f"{url}/review", json={"approve": True}).status_code == 403
    _sign_in(client, head)
    assert _code(client.post(f"{url}/review", json={"approve": False})) == (422, "note_needed")
    back = _ok(client.post(f"{url}/review", json={"approve": False, "note": "Name the team"}))
    assert (back["status"], back["review_note"]) == ("drafting", "Name the team")
    _sign_in(client, a.email)
    _ok(client.put(f"{url}/report/D1", json={"text": "QE07, SV04, QH01"}))
    _ok(client.post(f"{url}/submit"))
    _sign_in(client, head)
    approved = _ok(client.post(f"{url}/review", json={"approve": True}))
    assert approved["status"] == "approved" and approved["people"]["approved_by"] == "QH01"

    # Act and close: the fixes first, then every suspect part sorted.
    assert _code(client.post(f"{url}/close")) == (409, "actions_open")
    act = approved["actions"][0]["id"]
    _ok(client.post(f"{url}/actions/{act}/done", json={"evidence": "500 of 500 in limit"}))
    assert _code(client.post(f"{url}/close")) == (409, "containment_open")
    for t in contained["tasks"]:
        if t["id"] != sort[0]:
            _ok(client.post(f"/containment-tasks/{t['id']}/done", json={}))
    closed = _ok(client.post(f"{url}/close"))
    assert closed["status"] == "closed"
    assert "3 of 3 done" in closed["report"]["D3"]["text"]

    # Both files come out; the Word one holds the sections, the action's result and the sign-off.
    pdf = client.get(f"{url}/report.pdf")
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    word = client.get(f"{url}/report.docx")
    assert word.status_code == 200 and f"8D-{closed['number']}.docx" in str(word.headers)
    doc = Document(io.BytesIO(word.content))
    cells = [c.text for t in doc.tables for row in t.rows for c in row.cells]
    text = "\n".join([p.text for p in doc.paragraphs] + cells)
    for want in ("QE07, SV04, QH01", "D7 by hand.", "500 of 500 in limit", "QH01", "3 of 3 done"):
        assert want in text, want

    # History: newest first, named people, matches the audit trail; another tenant sees nothing.
    items = client.get(f"{url}/history").json()["items"]
    assert items[0]["data"]["to"] == "closed" and items[0]["who"] == "QH01"
    assert [i["action"] for i in reversed(items)] == _actions(owner, a, draft["id"])
    assert set(items[0]) == {"at", "who", "action", "data"}  # no IP address
    edited = next(i for i in items if i["action"] == "ncr.updated")
    assert edited["data"]["serials_removed"] == ["BRK220-TYPO"]
    _sign_in(client, b.email)
    for resp in (
        client.get(f"{url}/history"),
        client.get(f"{url}/report.docx"),
        client.put(url, json=_edit(returned)),
    ):
        assert resp.status_code == 404


def test_fix_a_serial_before_containment(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    """An investigating NCR stays valid while it's corrected; auditors can't change it."""
    _sign_in(client, a.email)
    _load(client, a, BROKEN / "mini_clean.xlsx")
    known = _serials(owner, a)
    ncr = _ok(client.post("/ncrs", json=_form(a, known[:1])))
    url = f"/ncrs/{ncr['id']}"
    assert _code(client.put(url, json=_edit(["NOPE"]))) == (422, "unknown_serials")
    assert _code(client.put(url, json=_edit([]))) == (422, "serials_required")
    assert client.get(url).json()["serials"] == known[:1]
    assert _ok(client.put(url, json=_edit(known[:2])))["returned"] == 2
    before = len(client.get(f"{url}/history").json()["items"])
    _ok(client.put(url, json=_edit(known[:2])))  # nothing changed, nothing recorded
    assert len(client.get(f"{url}/history").json()["items"]) == before
    _sign_in(client, _add_user(owner, a, "auditor", "AU01"))
    assert client.put(url, json=_edit(known[:1])).status_code == 403
    assert client.get(f"{url}/history").status_code == 200


def _serials(owner: psycopg.Connection, t: Seeded) -> list[str]:
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        rows = owner.execute(
            "SELECT DISTINCT serial_no FROM production_events ORDER BY serial_no LIMIT 2"
        ).fetchall()
    return [r[0] for r in rows]
