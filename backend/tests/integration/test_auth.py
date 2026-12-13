"""Employee ID sign-in (ADR-012), session cookie, sign-out, the per-IP cap, issuing IDs and the
audit trail. Test DB + Redis db 15."""

import json
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

import httpx2
import psycopg
import pytest
import redis
from fastapi.testclient import TestClient

from app.main import create_app
from app.modules.identity import employee_ids
from tests.helpers import Seeded, login_digest_for, login_id_for, seed_tenant, set_context
from tests.helpers import api_settings as _settings

IP = ("10.20.30.40", 50000)  # a real IP, so the per-IP cap applies ("testclient" has none)


@pytest.fixture
def client(r: redis.Redis) -> Iterator[TestClient]:
    with TestClient(create_app(_settings()), client=IP) as c:
        yield c


def _update_user(
    owner: psycopg.Connection, t: Seeded, sql: str, params: tuple[object, ...]
) -> None:
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        owner.execute(sql, params)


@pytest.fixture
def tenant(owner: psycopg.Connection) -> Seeded:
    t = seed_tenant(owner)
    _update_user(owner, t, "UPDATE users SET employee_id = 'QE07' WHERE id = %s", (t.user_id,))
    return t


def _sign_in(client: TestClient, who: str | Seeded) -> httpx2.Response:
    employee_id = login_id_for(who.email) if isinstance(who, Seeded) else who
    return client.post("/auth/sign-in", json={"employee_id": employee_id})


def _audit_actions(owner: psycopg.Connection, t: Seeded) -> list[str]:
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        rows = owner.execute("SELECT action FROM audit_events ORDER BY occurred_at").fetchall()
    return [row[0] for row in rows]


# ---- the ID itself ---------------------------------------------------------------------------


def test_generated_ids_are_formatted_random_and_forgiving_to_type() -> None:
    ids = {employee_ids.generate() for _ in range(200)}
    assert len(ids) == 200
    one = next(iter(ids))
    assert len(one) == 14 and one[4] == one[9] == "-"
    norm = employee_ids.normalize(one)
    assert norm is not None
    # Lower case, spaces instead of dashes and the read-alikes O/I/L all still match.
    sloppy = one.lower().replace("-", " ").replace("0", "o").replace("1", "l")
    assert employee_ids.normalize(sloppy) == norm
    assert employee_ids.normalize("QE07") is None
    assert employee_ids.normalize("UUUU-UUUU-UUUU") is None  # U is not in the alphabet


def test_only_a_keyed_hash_is_stored(owner: psycopg.Connection, tenant: Seeded) -> None:
    with owner.transaction():
        set_context(owner, tenant.tenant_id, tenant.plant_ids)
        (stored,) = owner.execute(
            "SELECT login_id_hash FROM users WHERE id = %s", (tenant.user_id,)
        ).fetchone() or (None,)
    norm = employee_ids.normalize(login_id_for(tenant.email))
    assert stored == login_digest_for(tenant.email) and norm and norm not in str(stored)
    assert stored != employee_ids.digest(norm, "another-pepper")


# ---- sign-in -----------------------------------------------------------------------------------


def test_employee_id_sign_in_sets_a_safe_cookie_and_me_shows_the_user(
    client: TestClient, tenant: Seeded
) -> None:
    resp = _sign_in(client, login_id_for(tenant.email).lower().replace("-", " "))
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["user"]["id"] == str(tenant.user_id)
    assert body["user"]["employee_id"] == "QE07"  # the badge number, not the sign-in ID
    assert body["tenant"]["id"] == str(tenant.tenant_id)
    assert [p["code"] for p in body["plants"]] == ["MNS"]
    assert body["session"]["signed_with"] == "employee_id"

    cookie = resp.headers["set-cookie"].lower()
    assert "rq_session=" in cookie and "httponly" in cookie and "samesite=lax" in cookie
    assert "max-age=43200" in cookie  # 12 h

    me = client.get("/auth/me")
    assert me.status_code == 200 and me.json()["user"]["id"] == str(tenant.user_id)


def test_cookie_is_secure_outside_plain_http_tests(r: redis.Redis, tenant: Seeded) -> None:
    with TestClient(create_app(_settings(session_cookie_secure=True))) as c:
        resp = _sign_in(c, tenant)
    assert "secure" in resp.headers["set-cookie"].lower()


def _without_request_id(body: dict[str, dict[str, str]]) -> dict[str, str]:
    return {k: v for k, v in body["error"].items() if k != "request_id"}


def test_badge_numbers_emails_and_unknown_ids_get_the_same_answer(
    client: TestClient, tenant: Seeded
) -> None:
    answers = [_sign_in(client, x) for x in ("QE07", tenant.email, employee_ids.generate())]
    assert {a.status_code for a in answers} == {401}
    assert {json.dumps(_without_request_id(a.json())) for a in answers} == {
        json.dumps(
            {
                "code": "invalid_employee_id",
                "message": "We don't recognise that Employee ID. "
                "Check it and try again, or ask your admin.",
            }
        )
    }
    assert all("set-cookie" not in a.headers for a in answers)
    assert client.get("/auth/me").status_code == 401


def test_wrong_ids_are_capped_per_ip(client: TestClient, tenant: Seeded, r: redis.Redis) -> None:
    for _ in range(10):
        assert _sign_in(client, employee_ids.generate()).status_code == 401
    capped = _sign_in(client, tenant)  # even the right ID waits out the window
    assert capped.status_code == 429 and capped.json()["error"]["code"] == "too_many_tries"
    assert 0 < r.ttl(f"signin_fail:{IP[0]}") <= 15 * 60
    # Another device is not affected.
    with TestClient(create_app(_settings()), client=("10.20.30.41", 1)) as other:
        assert _sign_in(other, tenant).status_code == 200


def test_sign_out_ends_the_session_everywhere_it_is_used(
    client: TestClient, tenant: Seeded, r: redis.Redis
) -> None:
    _sign_in(client, tenant)
    token = client.cookies.get("rq_session")
    assert token and len(r.keys("sess:*")) == 1

    out = client.post("/auth/sign-out")
    assert out.status_code == 204
    assert r.keys("sess:*") == []
    assert client.get("/auth/me").status_code == 401
    # A copied cookie is dead too.
    client.cookies.set("rq_session", token)
    assert client.get("/auth/me").status_code == 401


def test_redis_holds_only_a_hash_of_the_token(
    client: TestClient, tenant: Seeded, r: redis.Redis
) -> None:
    _sign_in(client, tenant)
    token = client.cookies.get("rq_session")
    assert token
    keys = r.keys("sess:*")
    assert len(keys) == 1 and token not in keys[0]
    assert 0 < r.ttl(keys[0]) <= 30 * 60  # idle window


def test_session_hard_limit_is_12_hours(client: TestClient, tenant: Seeded, r: redis.Redis) -> None:
    _sign_in(client, tenant)
    (key,) = r.keys("sess:*")
    data = json.loads(r.get(key) or "{}")
    data["created_at"] = (datetime.now(UTC) - timedelta(hours=12, seconds=1)).isoformat()
    r.set(key, json.dumps(data), ex=600)
    assert client.get("/auth/me").status_code == 401
    assert r.keys("sess:*") == []


def test_paused_users_and_users_without_a_plant_cannot_sign_in(
    client: TestClient, tenant: Seeded, owner: psycopg.Connection
) -> None:
    _update_user(owner, tenant, "DELETE FROM memberships WHERE user_id = %s", (tenant.user_id,))
    resp = _sign_in(client, tenant)
    assert resp.status_code == 403 and resp.json()["error"]["code"] == "no_plant"

    _update_user(
        owner, tenant, "UPDATE users SET state = 'suspended' WHERE id = %s", (tenant.user_id,)
    )
    resp = _sign_in(client, tenant)
    assert resp.status_code == 403 and resp.json()["error"]["code"] == "access_paused"


def test_every_attempt_is_audited(
    client: TestClient, tenant: Seeded, owner: psycopg.Connection
) -> None:
    _update_user(
        owner, tenant, "UPDATE users SET state = 'suspended' WHERE id = %s", (tenant.user_id,)
    )
    _sign_in(client, tenant)
    _update_user(
        owner, tenant, "UPDATE users SET state = 'active' WHERE id = %s", (tenant.user_id,)
    )
    _sign_in(client, tenant)
    client.post("/auth/sign-out")
    assert _audit_actions(owner, tenant) == [
        "auth.sign_in.failed",
        "auth.sign_in.succeeded",
        "auth.signed_out",
    ]
    with owner.transaction():
        set_context(owner, tenant.tenant_id, tenant.plant_ids)
        row = owner.execute(
            "SELECT actor_type, actor_id, data->>'reason', request_id IS NOT NULL "
            "FROM audit_events WHERE action = 'auth.sign_in.failed'"
        ).fetchone()
    assert row == ("user", tenant.user_id, "access_paused", True)


# ---- issuing IDs -------------------------------------------------------------------------------


def _add_person(owner: psycopg.Connection, t: Seeded, role: str) -> tuple[uuid.UUID, str]:
    email = f"{role}-{uuid.uuid4().hex[:6]}@{t.slug}.example"
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        uid = owner.execute(
            "INSERT INTO users (tenant_id, email, display_name, state, login_id_hash) "
            "VALUES (%s, %s, %s, 'active', %s) RETURNING id",
            (t.tenant_id, email, role, login_digest_for(email)),
        ).fetchone()[0]  # type: ignore[index]
        owner.execute(
            "INSERT INTO memberships (tenant_id, user_id, plant_id, roles) "
            "SELECT %s, %s, unnest(%s::uuid[]), ARRAY[%s]",
            (t.tenant_id, uid, t.plant_ids, role),
        )
    return uid, email


def test_an_admin_issues_a_new_id_and_the_old_one_and_its_sessions_end(
    client: TestClient, tenant: Seeded, owner: psycopg.Connection, r: redis.Redis
) -> None:
    _, admin_email = _add_person(owner, tenant, "admin")
    # The QE is signed in on another device.
    with TestClient(create_app(_settings()), client=("10.20.30.42", 1)) as qe:
        assert _sign_in(qe, tenant).status_code == 200

        assert _sign_in(client, login_id_for(admin_email)).status_code == 200
        resp = client.post(f"/users/{tenant.user_id}/employee-id")
        assert resp.status_code == 200, resp.text
        assert resp.headers["cache-control"] == "no-store"
        new_id = resp.json()["employee_id"]
        assert employee_ids.normalize(new_id) and resp.json()["hint"] == new_id[-4:]

        assert qe.get("/auth/me").status_code == 401  # their sessions ended
        assert _sign_in(qe, tenant).status_code == 401  # the old ID is dead
        assert _sign_in(qe, new_id).status_code == 200
    assert "auth.employee_id.issued" in _audit_actions(owner, tenant)


def test_only_admins_issue_ids_and_only_in_their_own_tenant(
    client: TestClient, tenant: Seeded, owner: psycopg.Connection
) -> None:
    assert _sign_in(client, tenant).status_code == 200  # a QE
    assert client.post(f"/users/{tenant.user_id}/employee-id").status_code == 403

    other = seed_tenant(owner)
    _, admin_email = _add_person(owner, tenant, "admin")
    client.cookies.clear()
    assert _sign_in(client, login_id_for(admin_email)).status_code == 200
    resp = client.post(f"/users/{other.user_id}/employee-id")
    assert resp.status_code == 404 and resp.json()["error"]["code"] == "user_not_found"


def test_admins_list_people_with_only_the_id_hint(
    client: TestClient, tenant: Seeded, owner: psycopg.Connection
) -> None:
    assert _sign_in(client, tenant).status_code == 200  # a QE cannot list people
    assert client.get("/users").status_code == 403

    other = seed_tenant(owner)  # someone in another company stays out of the list
    _, admin_email = _add_person(owner, tenant, "admin")
    client.cookies.clear()
    assert _sign_in(client, login_id_for(admin_email)).status_code == 200
    resp = client.get("/users")
    assert resp.status_code == 200, resp.text
    items = {p["id"]: p for p in resp.json()["items"]}
    assert str(other.user_id) not in items
    qe = items[str(tenant.user_id)]
    assert qe["login_id_hint"] == login_id_for(tenant.email)[-4:]
    assert [p["plant_code"] for p in qe["plants"]] == ["MNS"]
    assert login_id_for(tenant.email) not in resp.text  # the full ID is never sent back
