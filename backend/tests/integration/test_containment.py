"""Slice 2 over HTTP, known answers: load week 47, raise the CC-2026-118 NCR with the 14 returned
serials, check the suggested suspect range against Tanvi's answer key, confirm it, tick a task on
the floor. Plus the state machine, the permission rules and tenant isolation."""

import uuid
from collections.abc import Iterator
from typing import Any

import psycopg
import pytest
import redis
from fastapi.testclient import TestClient

from app.main import create_app
from tests.demo_data import BROKEN, WEEK47_FIXED, answer_key, needs_generated
from tests.helpers import (
    Seeded,
    api_settings,
    login_digest_for,
    login_id_for,
    seed_tenant,
    set_context,
)


def _add_user(owner: psycopg.Connection, t: Seeded, role: str, employee_id: str) -> str:
    """Another person in tenant t with one role in every plant; returns their email."""
    email = f"{role}-{uuid.uuid4().hex[:6]}@{t.slug}.example"
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        uid = owner.execute(
            "INSERT INTO users (tenant_id, email, employee_id, display_name, state, "
            "login_id_hash) VALUES (%s, %s, %s, %s, 'active', %s) RETURNING id",
            (t.tenant_id, email, employee_id, role, login_digest_for(email)),
        ).fetchone()[0]  # type: ignore[index]
        owner.execute(
            "INSERT INTO memberships (tenant_id, user_id, plant_id, roles) "
            "SELECT %s, %s, unnest(%s::uuid[]), ARRAY[%s]",
            (t.tenant_id, uid, t.plant_ids, role),
        )
    return email


@pytest.fixture
def a(owner: psycopg.Connection) -> Seeded:
    return seed_tenant(owner)


@pytest.fixture
def b(owner: psycopg.Connection) -> Seeded:
    return seed_tenant(owner)


@pytest.fixture
def client(r: redis.Redis) -> Iterator[TestClient]:
    with TestClient(create_app(api_settings(storage_backend="memory"))) as c:
        yield c


def _sign_in(client: TestClient, email: str) -> TestClient:
    client.cookies.clear()
    resp = client.post("/auth/sign-in", json={"employee_id": login_id_for(email)})
    assert resp.status_code == 200, resp.text
    return client


def _load(client: TestClient, t: Seeded, path: Any) -> None:
    job = client.post(
        "/imports",
        data={"plant_id": str(t.plants["MNS"])},
        files={"file": (path.name, path.read_bytes())},
    ).json()
    assert client.post(f"/imports/{job['id']}/load").status_code == 200


def _form(t: Seeded, serials: list[str], investigate: bool = True) -> dict[str, Any]:
    return {
        "plant_id": str(t.plants["MNS"]),
        "title": "Cracked BRK-220 brackets",
        "customer": "OEM-A",
        "complaint_ref": "CC-2026-118",
        "defect_code": "CRK-01",
        "serials": serials,
        "investigate": investigate,
    }


def _actions(owner: psycopg.Connection, t: Seeded, ncr_id: str) -> list[str]:
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        rows = owner.execute(
            "SELECT action FROM audit_events WHERE entity_id = %s ORDER BY occurred_at, id",
            (ncr_id,),
        ).fetchall()
    return [r[0] for r in rows]


@needs_generated
def test_cc_2026_118_suspect_range_matches_the_answer_key(
    client: TestClient, a: Seeded, b: Seeded, owner: psycopg.Connection
) -> None:
    key = answer_key()
    returned = [r["serial"] for r in key["returned"]]
    rng = key["suspect_range"]
    _sign_in(client, a.email)
    _load(client, a, WEEK47_FIXED)

    # New NCR: the plant's own crack rejects from the file just added are offered to confirm.
    rej = client.post(
        "/ncrs/defect-rejects", json={"plant_id": str(a.plants["MNS"]), "defect_code": "CRK-01"}
    ).json()
    assert rej["import_id"] and rej["total"] == len(rej["rejects"]) > 0
    assert {(r["line"], r["station"]) for r in rej["rejects"]} == {("L3", "ST30")}
    ats = [r["at"] for r in rej["rejects"]]
    assert ats == sorted(ats)
    none = client.post(
        "/ncrs/defect-rejects", json={"plant_id": str(a.plants["MNS"]), "defect_code": "BUR-04"}
    ).json()
    assert none["total"] == 0 and none["rejects"] == []

    # New NCR: a typo is flagged and blocks "Create and investigate".
    typo = [*returned, "brk220-l3-9999999 "]
    check = client.post(
        "/ncrs/serial-check", json={"plant_id": str(a.plants["MNS"]), "serials": typo}
    ).json()
    assert check["found"] == returned and check["unknown"] == ["BRK220-L3-9999999"]
    assert check["lines"] == ["L3"] and check["part_nos"] == ["BRK-220"]
    refused = client.post("/ncrs", json=_form(a, typo))
    assert refused.status_code == 422
    assert refused.json()["error"]["unknown"] == ["BRK220-L3-9999999"]

    created = client.post("/ncrs", json=_form(a, returned))
    assert created.status_code == 201, created.text
    ncr = created.json()
    assert ncr["status"] == "investigating" and ncr["returned"] == 14
    assert (ncr["line"], ncr["part_no"]) == ("L3", "BRK-220")

    # The suggestion: die T-42 at ST20, exactly the answer key's range.
    trace = client.get(f"/ncrs/{ncr['id']}/trace").json()
    s = trace["suggested"]
    c = s["candidate"]
    assert (c["id"], c["value"]) == ("tool:ST20", "T-42")
    assert (c["first_serial"], c["last_serial"], s["parts"]) == (
        rng["first"],
        rng["last"],
        rng["count"],
    )
    assert c["started_by"]["tool_out"] == "T-41" and c["open_end"] is True
    assert s["out_of_limit"] == key["st20_force"]["above_usl_in_range"] == 529
    top = s["limits"][0]
    assert (top["station"], top["parameter"], top["side"], top["lim"], top["parts"]) == (
        "ST20",
        "press_force",
        "above",
        195.0,
        529,
    )
    assert s["caught_in_house"] == sum(key["caught_in_house"].values()) == 161
    assert s["locations"] == rng["locations"]
    assert s["returned"] == 14
    # Every other run holding all 14, shortest first; the coil is only one of them.
    assert [(x["id"], x["parts"]) for x in trace["candidates"]] == [
        ("tool:ST20", 1246),
        ("lot:NUT", 1371),
        ("tool:ST30", 2045),
        ("tool:ST10", 3823),
        ("tool:ST40", 4285),
        ("lot:COIL", key["ml_8815"]["count"]),
    ]
    coil = client.get(f"/ncrs/{ncr['id']}/trace", params={"pick": "lot:COIL"}).json()
    assert coil["suggested"]["candidate"]["value"] == "ML-8815"

    # A supervisor may tick but not block.
    supervisor = _add_user(owner, a, "production_supervisor", "SV04")
    _sign_in(client, supervisor)
    assert client.post(f"/ncrs/{ncr['id']}/containment", json={}).status_code == 403

    # Confirm and block: frozen range, tasks per location, status contained.
    _sign_in(client, a.email)
    confirmed = client.post(f"/ncrs/{ncr['id']}/containment", json={})
    assert confirmed.status_code == 200, confirmed.text
    d = confirmed.json()
    assert d["status"] == "contained" and d["contained_by"] == "QE"
    assert d["containment"]["candidate"]["id"] == "tool:ST20"
    assert d["containment"]["parts"] == 1246
    assert [(t["kind"], t["location"], t["parts"], t["status"]) for t in d["tasks"]] == [
        ("sort", "WH-2", 448, "open"),
        ("sort", "FG-07", 112, "open"),
        ("customer", "CUST", 525, "open"),
    ]
    again = client.post(f"/ncrs/{ncr['id']}/containment", json={})
    assert again.status_code == 409 and again.json()["error"]["code"] == "bad_transition"

    # The floor: only sorting tasks; a tick shows on the NCR.
    _sign_in(client, supervisor)
    floor = client.get("/floor/tasks").json()["items"]
    assert [(f["task"]["location"], f["ncr_number"]) for f in floor] == [
        ("WH-2", ncr["number"]),
        ("FG-07", ncr["number"]),
    ]
    assert floor[0]["first_serial"] == rng["first"]
    wh2 = floor[0]["task"]["id"]
    ticked = client.post(f"/containment-tasks/{wh2}/done", json={"note": "448 held"})
    assert ticked.status_code == 200 and ticked.json()["done_by"] == "SV04"
    assert client.post(f"/containment-tasks/{wh2}/done", json={}).status_code == 409

    _sign_in(client, a.email)
    tasks = client.get(f"/ncrs/{ncr['id']}").json()["tasks"]
    assert (tasks[0]["status"], tasks[0]["done_by"], tasks[0]["note"]) == (
        "done",
        "SV04",
        "448 held",
    )

    assert _actions(owner, a, ncr["id"]) == [
        "ncr.created",
        "ncr.status_changed",
        "ncr.range_confirmed",
        "ncr.status_changed",
        "containment.task_done",
    ]

    # Tenant B: nothing of it exists.
    _sign_in(client, b.email)
    other = client.post(
        "/ncrs/defect-rejects", json={"plant_id": str(b.plants["MNS"]), "defect_code": "CRK-01"}
    ).json()
    assert other == {"import_id": None, "defect_code": "CRK-01", "total": 0, "rejects": []}
    other_plant = client.post(
        "/ncrs/defect-rejects", json={"plant_id": str(a.plants["MNS"]), "defect_code": "CRK-01"}
    )
    assert other_plant.status_code in (403, 404)
    assert client.get(f"/ncrs/{ncr['id']}").status_code == 404
    assert client.get(f"/ncrs/{ncr['id']}/trace").status_code == 404
    assert client.post(f"/ncrs/{ncr['id']}/containment", json={}).status_code == 404
    assert client.post(f"/containment-tasks/{tasks[1]['id']}/done", json={}).status_code == 404
    assert client.get("/floor/tasks").json()["items"] == []
    assert (
        client.post(
            "/ncrs/serial-check", json={"plant_id": str(b.plants["MNS"]), "serials": returned}
        ).json()["unknown"]
        == returned
    )


def test_state_machine_and_guards(client: TestClient, a: Seeded, owner: psycopg.Connection) -> None:
    _sign_in(client, a.email)
    _load(client, a, BROKEN / "mini_clean.xlsx")

    # Investigating needs at least one serial; a draft doesn't.
    none = client.post("/ncrs", json=_form(a, []))
    assert none.status_code == 422 and none.json()["error"]["code"] == "serials_required"
    draft = client.post("/ncrs", json=_form(a, ["NOT-A-SERIAL"], investigate=False)).json()
    assert draft["status"] == "draft"

    # draft -> contained skips a step: 409, nothing changes.
    resp = client.post(f"/ncrs/{draft['id']}/containment", json={})
    assert resp.status_code == 409 and resp.json()["error"]["code"] == "bad_transition"
    detail = client.get(f"/ncrs/{draft['id']}").json()
    assert detail["status"] == "draft" and detail["tasks"] == []
    assert detail["serials"] == ["NOT-A-SERIAL"]

    # An auditor sees NCRs but can't block stock or tick tasks.
    auditor = _add_user(owner, a, "auditor", "AU01")
    _sign_in(client, auditor)
    assert client.get(f"/ncrs/{draft['id']}").status_code == 200
    assert client.post(f"/ncrs/{draft['id']}/containment", json={}).status_code == 403
    assert client.get("/floor/tasks").status_code == 403
