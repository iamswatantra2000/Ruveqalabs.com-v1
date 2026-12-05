"""ruveqalabs.com waitlist: public sign-up, one entry per email, rate-limited per IP."""

import re
from collections.abc import Iterator
from datetime import UTC, datetime
from typing import get_args

import psycopg
import pytest
import redis
from fastapi.testclient import TestClient

from app.main import create_app
from app.modules.waitlist.models import ROLES as MODEL_ROLES
from app.modules.waitlist.schemas import Role
from app.modules.waitlist.service import JOINS_PER_HOUR
from tests.helpers import api_settings


@pytest.fixture
def client(r: redis.Redis, owner: psycopg.Connection) -> Iterator[TestClient]:
    owner.execute("TRUNCATE waitlist_entries RESTART IDENTITY")
    with TestClient(create_app(api_settings())) as c:
        yield c


def _join(client: TestClient, email: str, role: str = "quality_engineer"):  # type: ignore[no-untyped-def]
    return client.post("/waitlist", json={"email": email, "role": role})


def test_join_gives_a_place_in_line(client: TestClient, owner: psycopg.Connection) -> None:
    resp = _join(client, "  QE@Plant.example  ")
    assert resp.status_code == 201, resp.text
    year = datetime.now(UTC).year
    assert resp.json() == {"ticket": f"WL-{year}-0001", "position": 1, "already_joined": False}
    assert _join(client, "head@plant.example", "quality_head").json()["position"] == 2

    row = owner.execute("SELECT email, role FROM waitlist_entries WHERE position = 1").fetchone()
    assert row == ("qe@plant.example", "quality_engineer")  # trimmed, lower case


def test_joining_twice_keeps_the_first_place(client: TestClient) -> None:
    first = _join(client, "qe@plant.example").json()
    again = _join(client, "QE@plant.example", "other")
    assert again.status_code == 200
    assert again.json() == {**first, "already_joined": True}


@pytest.mark.parametrize("email", ["", "qe", "qe@plant", "qe@@plant.example", "q e@plant.example"])
def test_bad_email_is_refused(client: TestClient, email: str) -> None:
    assert _join(client, email).status_code == 422


def test_unknown_role_is_refused(client: TestClient) -> None:
    assert _join(client, "qe@plant.example", "ceo").status_code == 422


def test_roles_match_the_migration(owner: psycopg.Connection) -> None:
    (check,) = owner.execute(
        "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
        "WHERE conname = 'ck_waitlist_entries_role_known'"
    ).fetchone() or ("",)
    in_db = set(re.findall(r"'([a-z_]+)'", check))
    assert in_db == set(get_args(Role)) == set(MODEL_ROLES)


def test_too_many_joins_from_one_ip(client: TestClient) -> None:
    for i in range(JOINS_PER_HOUR):
        assert _join(client, f"qe{i}@plant.example").status_code == 201
    blocked = _join(client, "late@plant.example")
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "too_many_requests"
