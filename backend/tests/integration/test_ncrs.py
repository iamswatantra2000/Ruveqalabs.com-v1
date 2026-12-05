"""T0.8: raise and read NCRs over HTTP; tenant B never sees tenant A's NCRs.

Tenant A: plants MNS (user is QE) and PUN (user is auditor). Tenant B: plant MNS (QE).
seed_tenant gives every plant one NCR numbered NCR-<code>-2026-014.
"""

import asyncio
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

import psycopg
import pytest
import redis
from fastapi.testclient import TestClient

from app.core.db import make_engine, make_sessionmaker
from app.main import create_app
from app.modules.identity.passwords import hash_password
from app.modules.identity.service import Actor
from app.modules.identity.sessions import Session
from app.modules.ncr import service as ncr_service
from tests.helpers import APP_URL, PASSWORD, Seeded, api_settings, seed_tenant, set_context

YEAR = datetime.now(UTC).year
FIRST_SEQ = 15 if YEAR == 2026 else 1  # continues after the seeded ...-2026-014


def _ready(owner: psycopg.Connection, t: Seeded, roles: dict[str, str]) -> Seeded:
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        owner.execute(
            "UPDATE users SET password_hash = %s WHERE id = %s",
            (hash_password(PASSWORD), t.user_id),
        )
        for code, role in roles.items():
            owner.execute(
                "UPDATE memberships SET roles = ARRAY[%s] WHERE plant_id = %s",
                (role, t.plants[code]),
            )
    return t


@pytest.fixture
def a(owner: psycopg.Connection) -> Seeded:
    t = seed_tenant(owner, ("MNS", "PUN"))
    return _ready(owner, t, {"MNS": "quality_engineer", "PUN": "auditor"})


@pytest.fixture
def b(owner: psycopg.Connection) -> Seeded:
    return _ready(owner, seed_tenant(owner), {"MNS": "quality_engineer"})


@pytest.fixture
def client(r: redis.Redis) -> Iterator[TestClient]:
    with TestClient(create_app(api_settings())) as c:
        yield c


def _as(client: TestClient, t: Seeded) -> TestClient:
    client.cookies.clear()
    resp = client.post("/auth/sign-in", json={"identifier": t.email, "password": PASSWORD})
    assert resp.status_code == 200, resp.text
    return client


def _raise(client: TestClient, plant_id: uuid.UUID, title: str = "BRK-220 cracks at hole 3"):  # type: ignore[no-untyped-def]
    return client.post("/ncrs", json={"plant_id": str(plant_id), "title": title})


def test_raise_an_ncr(client: TestClient, a: Seeded, owner: psycopg.Connection) -> None:
    resp = _raise(_as(client, a), a.plants["MNS"], "  BRK-220 cracks at hole 3  ")
    assert resp.status_code == 201, resp.text
    ncr = resp.json()
    assert ncr["number"] == f"NCR-MNS-{YEAR}-{FIRST_SEQ:03d}"
    assert ncr["title"] == "BRK-220 cracks at hole 3"  # trimmed
    assert ncr["status"] == "draft"
    assert ncr["plant_code"] == "MNS" and ncr["created_by"] == str(a.user_id)

    second = _raise(client, a.plants["MNS"]).json()
    assert second["number"] == f"NCR-MNS-{YEAR}-{FIRST_SEQ + 1:03d}"

    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        row = owner.execute(
            "SELECT actor_type, actor_id, plant_id, data->>'number', request_id IS NOT NULL "
            "FROM audit_events WHERE action = 'ncr.created' AND entity_id = %s",
            (ncr["id"],),
        ).fetchone()
    assert row == ("user", a.user_id, a.plants["MNS"], ncr["number"], True)


def test_raise_needs_the_right_in_that_plant(client: TestClient, a: Seeded, b: Seeded) -> None:
    _as(client, a)
    assert _raise(client, a.plants["PUN"]).status_code == 403  # auditor there
    assert _raise(client, b.plants["MNS"]).status_code == 403  # another tenant's plant
    assert _raise(client, a.plants["MNS"], "ab").status_code == 422  # title too short


def test_list_shows_newest_first_in_visible_plants(client: TestClient, a: Seeded) -> None:
    new = _raise(_as(client, a), a.plants["MNS"]).json()
    items = client.get("/ncrs").json()["items"]
    assert items[0]["id"] == new["id"]
    # Seeded NCRs in both plants: QE in MNS, and auditor (views 8Ds) in PUN.
    assert {i["id"] for i in items} == {new["id"], *map(str, a.ncrs.values())}
    assert client.get(f"/ncrs/{new['id']}").json()["number"] == new["number"]


def test_tenant_b_never_sees_tenant_a(client: TestClient, a: Seeded, b: Seeded) -> None:
    a_ncr = _raise(_as(client, a), a.plants["MNS"]).json()

    _as(client, b)
    items = client.get("/ncrs").json()["items"]
    assert {i["id"] for i in items} == {str(b.ncrs["MNS"])}
    missing = client.get(f"/ncrs/{a_ncr['id']}")
    assert missing.status_code == 404 and missing.json()["error"]["code"] == "ncr_not_found"
    # Same number in B's own MNS plant series: series are per tenant.
    assert _raise(client, b.plants["MNS"]).json()["number"] == a_ncr["number"]


def test_signed_out_gets_401(client: TestClient) -> None:
    assert client.get("/ncrs").status_code == 401
    assert _raise(client, uuid.uuid4()).status_code == 401


def test_parallel_raises_get_distinct_numbers(a: Seeded) -> None:
    now = datetime.now(UTC).isoformat()
    session = Session(
        user_id=str(a.user_id),
        tenant_id=str(a.tenant_id),
        plant_ids=[str(p) for p in a.plant_ids],
        device_type="laptop",
        signed_with="password",
        created_at=now,
        last_active=now,
    )
    actor = Actor(session, (a.plants["MNS"],))

    async def run() -> list[str]:
        engine = make_engine(APP_URL)
        sessions = make_sessionmaker(engine)
        try:
            infos = await asyncio.wait_for(
                asyncio.gather(
                    *(
                        ncr_service.raise_ncr(
                            sessions, actor, plant_id=a.plants["MNS"], title=f"burst {i}", ip=None
                        )
                        for i in range(10)
                    )
                ),
                timeout=timedelta(seconds=20).total_seconds(),
            )
        finally:
            await engine.dispose()
        return [i.number for i in infos]

    numbers = asyncio.run(run())
    expected = {f"NCR-MNS-{YEAR}-{FIRST_SEQ + i:03d}" for i in range(10)}
    assert sorted(numbers) == sorted(expected)
