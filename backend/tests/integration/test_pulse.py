"""GET /ncrs/pulse: the plant numbers on the Quality Intelligence dashboard, plant-scoped and
tenant-isolated. Tenant A: plants MNS (QE) and PUN (auditor), one seeded draft NCR each."""

from collections.abc import Iterator

import psycopg
import pytest
import redis
from fastapi.testclient import TestClient

from app.main import create_app
from tests.helpers import Seeded, api_settings, login_id_for, seed_tenant, set_context


@pytest.fixture
def client(r: redis.Redis) -> Iterator[TestClient]:
    with TestClient(create_app(api_settings())) as c:
        yield c


def _as(client: TestClient, t: Seeded) -> TestClient:
    client.cookies.clear()
    assert (
        client.post("/auth/sign-in", json={"employee_id": login_id_for(t.email)}).status_code == 200
    )
    return client


@pytest.fixture
def a(owner: psycopg.Connection) -> Seeded:
    t = seed_tenant(owner, ("MNS", "PUN"))
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        owner.execute(
            "UPDATE memberships SET roles = ARRAY['auditor'] WHERE plant_id = %s",
            (t.plants["PUN"],),
        )
        mns, pun = t.ncrs["MNS"], t.ncrs["PUN"]
        # MNS: contained, a customer complaint with 2 returned serials and 120 parts still to sort.
        owner.execute(
            "UPDATE ncrs SET status = 'contained', customer = 'Tata AutoComp', "
            "contained_at = now() WHERE id = %s",
            (mns,),
        )
        owner.execute(
            "INSERT INTO ncr_items (tenant_id, plant_id, ncr_id, position, serial_no) "
            "VALUES (%s, %s, %s, 1, 'S1'), (%s, %s, %s, 2, 'S2')",
            (t.tenant_id, t.plants["MNS"], mns) * 2,
        )
        owner.execute(
            "INSERT INTO containment_tasks "
            "(tenant_id, plant_id, ncr_id, position, kind, location, title, parts) "
            "VALUES (%s, %s, %s, 1, 'sort', 'WIP', 'Sort WIP', 120), "
            "(%s, %s, %s, 2, 'customer', 'Tata', 'Tell the customer', 9)",
            (t.tenant_id, t.plants["MNS"], mns) * 2,
        )
        # PUN: closed 4 days after it was raised.
        owner.execute(
            "UPDATE ncrs SET status = 'closed', created_at = now() - interval '6 days', "
            "closed_at = now() - interval '2 days' WHERE id = %s",
            (pun,),
        )
    return t


def test_pulse_counts_the_plants_i_can_see(client: TestClient, a: Seeded) -> None:
    p = _as(client, a).get("/ncrs/pulse")
    assert p.status_code == 200, p.text
    body = p.json()
    assert body["open"] == 1 and body["not_contained"] == 0
    assert body["parts_to_sort"] == 120 and body["parts_to_sort_ncr"] == "NCR-MNS-2026-014"
    assert body["median_days_to_close"] == 4.0 and body["closed_90d"] == 1
    assert body["complaints_30d"] == 1 and body["escaped_items_30d"] == 2
    assert len(body["raised_weekly"]) == 8 and sum(body["raised_weekly"]) == 2
    assert body["raised_weekly"][-1] == body["raised_this_week"] == 2


def test_pulse_never_counts_another_tenant(
    client: TestClient, a: Seeded, owner: psycopg.Connection
) -> None:
    b = seed_tenant(owner)
    body = _as(client, b).get("/ncrs/pulse").json()
    assert body["open"] == 1 and body["not_contained"] == 1  # only B's own seeded draft
    assert body["parts_to_sort"] == 0 and body["parts_to_sort_ncr"] is None
    assert body["median_days_to_close"] is None and body["complaints_30d"] == 0


def test_pulse_needs_sign_in(client: TestClient) -> None:
    client.cookies.clear()
    assert client.get("/ncrs/pulse").status_code == 401
