"""Parts that share no tool run and no material lot: the range and the cause are set by hand, and
the NCR still reaches a closed 8D."""

from datetime import datetime, timedelta
from typing import Any

import psycopg
from fastapi.testclient import TestClient

from tests.demo_data import WEEK47_FIXED, needs_generated
from tests.helpers import Seeded, set_context
from tests.integration.test_containment import (  # noqa: F401 - fixtures
    _add_user,
    _form,
    _load,
    _sign_in,
    a,
    b,
    client,
)
from tests.integration.test_ncr_flow import _code, _ok

REASON = "Coolant tank topped up with the wrong mix"


def _completed(owner: psycopg.Connection, t: Seeded) -> list[tuple[str, datetime]]:
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        rows = owner.execute(
            "SELECT serial_no, min(ts) FROM production_events WHERE event_type = 'completed' "
            "AND line = 'L3' GROUP BY serial_no ORDER BY 2, 1"
        ).fetchall()
    return [(r[0], r[1]) for r in rows]


@needs_generated
def test_parts_with_nothing_in_common_reach_a_closed_8d(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    head = _add_user(owner, a, "quality_head", "QH01")
    supervisor = _add_user(owner, a, "production_supervisor", "SV04")
    _sign_in(client, a.email)
    _load(client, a, WEEK47_FIXED)
    made = _completed(owner, a)
    first, last = made[100], made[-100]
    ncr = _ok(client.post("/ncrs", json=_form(a, [last[0], first[0]])))
    url = f"/ncrs/{ncr['id']}"
    trace = client.get(f"{url}/trace").json()
    assert trace["candidates"] == [] and trace["suggested"] is None
    assert _code(client.post(f"{url}/containment", json={})) == (409, "no_range")

    # A range that misses an affected part, is back to front or half given is refused.
    def check(**body: Any) -> Any:
        return client.post(f"{url}/range-check", json=body)

    t0, t1 = first[1], last[1]
    short = check(from_ts=t0.isoformat(), to_ts=(t1 - timedelta(hours=1)).isoformat())
    assert _code(short) == (422, "range_misses_parts")
    assert short.json()["error"]["outside"] == [last[0]]
    assert _code(check(from_ts=t1.isoformat(), to_ts=t0.isoformat())) == (422, "bad_range")
    assert _code(check(from_serial=first[0])) == (422, "bad_range")
    assert _code(check(from_serial=first[0], to_serial="NOPE")) == (422, "unknown_serials")
    assert check(from_ts="2026-11-20T10:00:00", to_ts="2026-11-21T10:00:00").status_code == 422

    # By serial and by time give the same range: every part finished between the two ends.
    inside = [m for m in made if t0 <= m[1] <= t1]
    by_serial = _ok(check(from_serial=last[0].lower(), to_serial=first[0]))
    by_time = _ok(check(from_ts=t0.isoformat(), to_ts=t1.isoformat()))
    assert by_serial == by_time
    assert by_serial["parts"] == len(inside) == sum(by_serial["locations"].values())
    assert by_serial["candidate"]["first_serial"] == inside[0][0]
    assert client.get(url).json()["status"] == "investigating"  # a check changes nothing

    # Who may do it, and only with a reason.
    manual = {"from_serial": first[0], "to_serial": last[0]}
    _sign_in(client, supervisor)
    assert client.post(f"{url}/range-check", json=manual).status_code == 403
    _sign_in(client, b.email)
    assert client.post(f"{url}/range-check", json=manual).status_code == 404
    _sign_in(client, a.email)
    no_reason = client.post(f"{url}/containment", json={"manual": manual})
    assert _code(no_reason) == (422, "reason_needed")
    d = _ok(client.post(f"{url}/containment", json={"manual": {**manual, "reason": REASON}}))
    assert d["status"] == "contained" and d["containment"]["parts"] == len(inside)
    assert d["containment"]["candidate"]["kind"] == "manual"
    assert _code(client.post(f"{url}/range-check", json=manual)) == (409, "wrong_step")

    # Find cause: whatever the data ranks is dismissed, the real cause is added by hand.
    cause = {"group": "occurrence", "label": "Wrong coolant mix", "why": "Lab report 221 shows 2%."}
    assert _code(client.post(f"{url}/findings/causes", json=cause)) == (409, "not_ranked")
    ranked = _ok(client.post(f"{url}/findings"))["findings"]["factors"]
    for f in ranked:
        _ok(client.post(f"{url}/findings/{f['id']}/decision", json={"decision": "dismissed"}))
    assert _code(client.post(f"{url}/causes/confirm")) == (409, "no_cause")
    _ok(client.post(f"{url}/findings/causes", json=cause))
    again = _ok(client.post(f"{url}/findings"))["findings"]["factors"]  # ranking again keeps it
    assert [f["label"] for f in again if f["kind"] == "person"] == ["Wrong coolant mix"]
    assert len({f["id"] for f in again}) == len(again)
    for f in again:
        if f["kind"] != "person":
            _ok(client.post(f"{url}/findings/{f['id']}/decision", json={"decision": "dismissed"}))
    d3 = _ok(client.post(f"{url}/causes/confirm"))["report"]["D3"]["text"]
    assert f"(set by hand). Why this range: {REASON}." in d3

    # And on to a closed 8D.
    for s in ("D1", "D2", "D4", "D7", "D8"):
        _ok(client.put(f"{url}/report/{s}", json={"text": f"{s} by hand."}))
    action = {"kind": "corrective", "title": "Lock the coolant tank", "owner": "Maintenance"}
    added = _ok(
        client.post(f"{url}/actions", json={**action, "due_on": "2026-12-20", "check": "Audit"})
    )
    _ok(client.post(f"{url}/submit"))
    _sign_in(client, head)
    _ok(client.post(f"{url}/review", json={"approve": True}))
    act = added["actions"][0]["id"]
    _ok(client.post(f"{url}/actions/{act}/done", json={"evidence": "Audit passed"}))
    for t in d["tasks"]:
        _ok(client.post(f"/containment-tasks/{t['id']}/done", json={}))
    assert _ok(client.post(f"{url}/close"))["status"] == "closed"
    assert client.get(f"{url}/report.pdf").content.startswith(b"%PDF")
    assert client.get(f"{url}/report.docx").status_code == 200
    items = client.get(f"{url}/history").json()["items"]
    assert (
        next(i for i in items if i["action"] == "ncr.range_confirmed")["data"]["reason"] == REASON
    )
    assert any(i["action"] == "ncr.cause_added" for i in items)


@needs_generated
def test_no_recorded_tool_change_means_no_tool_range(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    """Without tool changes nothing bounds a tool run, so the whole line must not be suggested."""
    _sign_in(client, a.email)
    _load(client, a, WEEK47_FIXED)
    made = _completed(owner, a)
    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        owner.execute("DELETE FROM equipment_events WHERE plant_id = %s", (a.plants["MNS"],))
    far = _ok(client.post("/ncrs", json=_form(a, [made[100][0], made[-100][0]])))
    trace = client.get(f"/ncrs/{far['id']}/trace").json()
    assert trace["candidates"] == [] and trace["suggested"] is None
    near = _ok(client.post("/ncrs", json=_form(a, [made[100][0], made[101][0]])))
    trace = client.get(f"/ncrs/{near['id']}/trace").json()
    assert {c["kind"] for c in trace["candidates"]} == {"lot"}
    assert trace["suggested"]["parts"] < len(made)
