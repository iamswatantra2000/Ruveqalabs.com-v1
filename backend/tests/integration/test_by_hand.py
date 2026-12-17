"""A plant with no data at all takes a complaint to a closed 8D (plan step 3, ADR-014), with lots
and with serials. What a person typed is marked as typed everywhere."""

import io
from typing import Any

import psycopg
import pytest
from docx import Document
from fastapi.testclient import TestClient

from tests.demo_data import BROKEN
from tests.helpers import Seeded, set_context
from tests.integration.test_containment import (  # noqa: F401 - fixtures
    _actions,
    _add_user,
    _load,
    _sign_in,
    a,
    b,
    client,
)
from tests.integration.test_ncr_flow import _ai, _code, _ok, _serials

WHY = "They are the only lots made with tool T2"
TOOL = {
    "kind": "tool",
    "started_at": "2026-12-01T14:00:00+05:30",
    "before": "T1",
    "after": "T2",
    "equipment_id": "IM-1",
}


def _typed(t: Seeded, **over: Any) -> dict[str, Any]:
    base = {
        "plant_id": str(t.plants["MNS"]),
        "title": "Burred HSG-40",
        "customer": "OEM-B",
        "complaint_ref": "CC-2026-131",
        "part_no": "HSG-40",
        "defect_code": "BUR-04",
        "by_hand": True,
        "unit_kind": "lot",
        "lots": [{"number": "m-105", "pieces": 14}],
        "investigate": True,
    }
    return base | over


def _row(number: str, pieces: int, place: str) -> dict[str, Any]:
    return {"number": number, "pieces": pieces, "place": place}


def _listed(*rows: dict[str, Any], reason: str = WHY) -> dict[str, Any]:
    return {"listed": {"units": list(rows), "reason": reason}}


BOTH_LOTS = _listed(
    _row("M-105", 2000, "stock"), _row("M-105", 3000, "customer"), _row("M-103", 5000, "stock")
)


def test_an_empty_plant_reaches_a_closed_8d(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _ai(monkeypatch, "fake")
    head = _add_user(owner, a, "quality_head", "QH01")
    supervisor = _add_user(owner, a, "production_supervisor", "SV04")
    _sign_in(client, a.email)

    # A draft may miss the piece count; investigating may not.
    uncounted = _typed(a, lots=[{"number": "M-105"}])
    assert _code(client.post("/ncrs", json=uncounted)) == (422, "pieces_needed")
    draft = _ok(client.post("/ncrs", json=uncounted | {"investigate": False}))
    url = f"/ncrs/{draft['id']}"
    assert client.get(url).json()["units"] == [{"number": "M-105", "pieces": None}]
    body = _typed(a)
    del body["plant_id"]
    started = _ok(client.put(url, json=body))
    assert (started["status"], started["returned"], started["line"]) == ("investigating", 14, None)
    detail = client.get(url).json()
    assert detail["by_hand"] and detail["unit_kind"] == "lot"
    assert detail["units"] == [{"number": "M-105", "pieces": 14}]

    # Contain: nothing that came back can be left out, or counted short.
    def block(*rows: dict[str, Any], **kw: Any) -> Any:
        return client.post(f"{url}/containment", json=_listed(*rows, **kw))

    assert _code(block(_row("M-103", 5000, "stock"))) == (422, "returned_missing")
    assert _code(block(_row("M-105", 13, "stock"))) == (422, "returned_missing")
    twice = block(_row("M-105", 20, "stock"), _row("M-105", 30, "stock"))
    assert _code(twice) == (422, "listed_twice")
    assert _code(block(_row("M-105", 20, "stock"), reason="  ")) == (422, "reason_needed")
    contained = _ok(client.post(f"{url}/containment", json=BOTH_LOTS))
    assert contained["containment"]["parts"] == 10_000
    assert [(t["kind"], t["title"], t["parts"]) for t in contained["tasks"]] == [
        ("sort", "Sort HSG-40 in stock", 7000),
        ("customer", "Ask OEM-B to hold the suspect HSG-40", 3000),
    ]
    assert contained["entered_by"] == {"D3": "QE"}
    floor = client.get("/floor/tasks").json()["items"]
    assert floor[0]["numbers"] == ["M-105", "M-103"]  # what the floor has to sort, exactly

    # Find cause: no ranking; a wrong entry is taken back, a wrong idea is dismissed.
    assert _code(client.post(f"{url}/findings")) == (409, "by_hand")
    assert _code(client.post(f"{url}/causes/confirm")) == (409, "no_cause")
    future = client.post(f"{url}/changes", json=TOOL | {"started_at": "2099-01-01T00:00:00Z"})
    assert _code(future) == (422, "in_future")
    typo = _ok(client.post(f"{url}/changes", json=TOOL | {"after": "T3"}))["changes"][0]["id"]
    left = _ok(client.post(f"{url}/changes/{typo}/withdraw"))
    assert left["changes"] == []
    assert _code(client.post(f"{url}/changes/{typo}/withdraw")) == (404, "change_not_found")
    resin = {**TOOL, "kind": "material", "before": None, "after": "Batch 7", "equipment_id": None}
    other = _ok(client.post(f"{url}/changes", json=resin))["changes"][0]["id"]
    dismissed = _ok(client.post(f"{url}/changes/{other}/decision", json={"cause": False}))
    assert dismissed["findings"]["factors"][0]["decision"] == "dismissed"
    assert _code(client.post(f"{url}/causes/confirm")) == (409, "no_cause")
    tool = _ok(client.post(f"{url}/changes", json=TOOL))["changes"][1]["id"]
    yes = f"{url}/changes/{tool}/decision"
    assert _code(client.post(yes, json={"cause": True})) == (422, "why_needed")
    known = "It starts with the first pieces after the change"
    found = _ok(client.post(yes, json={"cause": True, "why": known}))["findings"]["factors"]
    assert found[1]["label"] == "Tool changed from T1 to T2 on IM-1"
    assert found[1]["kind"] == "person" and found[1]["score"] == 0 and not found[1]["evidence"]
    escape = {"group": "escape", "label": "No burr check after a tool change"}
    assert (
        client.post(f"{url}/findings/causes", json=escape | {"group": "occurrence"}).status_code
        == 422
    )
    _ok(client.post(f"{url}/findings/causes", json=escape))
    pending = _ok(client.post(f"{url}/changes", json=TOOL | {"kind": "method"}))["changes"][2]["id"]
    assert _code(client.post(f"{url}/causes/confirm")) == (409, "undecided")
    _ok(client.post(f"{url}/changes/{pending}/withdraw"))
    writing = _ok(client.post(f"{url}/causes/confirm"))
    assert writing["entered_by"] == {"D3": "QE", "D4": "QE"}
    d3 = writing["report"]["D3"]["text"]
    assert "Lots M-105 and M-103 were blocked, 10,000 pieces in all (entered by hand)." in d3
    assert "7,000 in stock and 3,000 at the customer" in d3 and "in house" not in d3

    # Write, approve, act, close.
    d2 = _ok(client.post(f"{url}/report/D2/draft"))["report"]["D2"]["text"]
    assert "14 from lot M-105 (entered by hand)" in d2 and "line" not in d2
    d4 = _ok(client.post(f"{url}/report/D4/draft"))["report"]["D4"]
    assert "Tool changed from T1 to T2 on IM-1" in d4["text"] and "Batch 7" not in d4["text"]
    assert any("entered by hand by the engineer" in x for x in d4["sources"].values())
    for d in ("D2", "D4"):
        _ok(client.put(f"{url}/report/{d}", json={"accept": True}))
    for d in ("D1", "D7", "D8"):
        _ok(client.put(f"{url}/report/{d}", json={"text": f"{d} by hand."}))
    action = {"kind": "corrective", "title": "Repair T2", "owner": "Toolroom"}
    action |= {"due_on": "2026-12-20", "check": "First 500 pieces"}
    act = _ok(client.post(f"{url}/actions", json=action))["actions"][0]["id"]
    _ok(client.post(f"{url}/submit"))
    _sign_in(client, head)
    _ok(client.post(f"{url}/review", json={"approve": True}))
    _ok(client.post(f"{url}/actions/{act}/done", json={"evidence": "500 of 500 clean"}))
    _sign_in(client, supervisor)
    for t in contained["tasks"]:
        _ok(client.post(f"/containment-tasks/{t['id']}/done", json={}))
    _sign_in(client, head)
    assert _ok(client.post(f"{url}/close"))["status"] == "closed"

    # The customer sees what was typed, and by whom.
    assert client.get(f"{url}/report.pdf").content.startswith(b"%PDF")
    doc = Document(io.BytesIO(client.get(f"{url}/report.docx").content))
    cells = [c.text for t in doc.tables for row in t.rows for c in row.cells]
    text = "\n".join([p.text for p in doc.paragraphs] + cells)
    for want in (
        "From the containment record · facts entered by hand by QE",
        "AI draft, accepted by the QE · facts entered by hand by QE",
        "Pieces returned",
        "IM-1",
        "Changed 1 Dec 2026 14:00.",
    ):
        assert want in text, want

    # History says it too, and the withdrawn entry is still in the database.
    items = client.get(f"{url}/history").json()["items"]
    actions = [i["action"] for i in reversed(items)]
    assert actions == _actions(owner, a, draft["id"])
    assert actions.count("ncr.change_withdrawn") == 2
    blocked = next(i for i in items if i["action"] == "ncr.range_confirmed")["data"]
    assert blocked["by_hand"] is True and len(blocked["units"]) == 3
    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        kept = owner.execute("SELECT count(*), count(withdrawn_at) FROM plant_changes").fetchone()
        assert kept == (4, 2)
    with owner.transaction():
        set_context(owner, b.tenant_id, b.plant_ids)
        assert owner.execute("SELECT count(*) FROM plant_changes").fetchone() == (0,)

    # Pieces, not rows, on the dashboard; nothing for another company.
    pulse = client.get("/ncrs/pulse").json()
    assert pulse["escaped_items_30d"] == 14
    _sign_in(client, b.email)
    assert client.post(f"{url}/changes", json=TOOL).status_code == 404


def test_typed_serials_and_an_export_that_arrives_later(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    _sign_in(client, a.email)
    serials = _typed(a, unit_kind="serial", lots=[], serials=["S-1", "s-2"])
    mixed = _typed(a, by_hand=False)
    assert client.post("/ncrs", json=mixed).status_code == 422  # lots are only ever typed
    doubled = _typed(a, lots=[{"number": "M-1", "pieces": 1}, {"number": "m-1 ", "pieces": 2}])
    assert _code(client.post("/ncrs", json=doubled)) == (422, "listed_twice")
    ncr = _ok(client.post("/ncrs", json=serials))
    url = f"/ncrs/{ncr['id']}"
    assert ncr["returned"] == 2
    part = client.post(f"{url}/containment", json=_listed(_row("S-1", 1, "stock")))
    assert _code(part) == (422, "returned_missing")
    rows = (_row("S-1", 1, "scrapped"), _row("S-2", 1, "scrapped"))
    done = _ok(client.post(f"{url}/containment", json=_listed(*rows)))
    assert done["tasks"] == [] and done["containment"]["parts"] == 2

    # Once an export holds the typed serials, they are traced and lose the mark.
    _load(client, a, BROKEN / "mini_clean.xlsx")
    known = _serials(owner, a)
    assert _code(client.post("/ncrs", json=serials | {"serials": known})) == (409, "in_plant_data")
    late = _ok(client.post("/ncrs", json=serials | {"serials": known, "investigate": False}))
    url = f"/ncrs/{late['id']}"
    body = {k: v for k, v in serials.items() if k != "plant_id"} | {"serials": known}
    assert _code(client.put(url, json=body)) == (409, "in_plant_data")
    traced = _ok(client.put(url, json=body | {"by_hand": False}))
    assert traced["line"] and client.get(url).json()["by_hand"] is False
    by_list = _listed(*[_row(x, 1, "stock") for x in known])
    assert _code(client.post(f"{url}/containment", json=by_list)) == (409, "in_plant_data")


def test_an_export_before_containment_turns_typed_serials_into_plant_data(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    _sign_in(client, a.email)
    _load(client, a, BROKEN / "mini_clean.xlsx")
    known = _serials(owner, a)[:1]
    job = client.get("/imports").json()["items"][0]["id"]
    _ok(client.post(f"/imports/{job}/rollback"))
    ncr = _ok(client.post("/ncrs", json=_typed(a, unit_kind="serial", lots=[], serials=known)))
    url = f"/ncrs/{ncr['id']}"
    _load(client, a, BROKEN / "mini_clean.xlsx")
    by_list = client.post(f"{url}/containment", json=_listed(_row(known[0], 1, "stock")))
    assert _code(by_list) == (409, "in_plant_data")
    candidates = client.get(f"{url}/trace").json()["candidates"]
    assert candidates
    traced = _ok(client.post(f"{url}/containment", json={"pick": candidates[0]["id"]}))
    assert traced["by_hand"] is False and traced["line"] and traced["entered_by"] == {}
