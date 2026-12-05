"""T0.6: password sign-in, session cookie, sign-out, lockout, audit. Test DB + Redis db 15."""

import json
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

import httpx2
import psycopg
import pytest
import redis
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.modules.identity.passwords import hash_password
from tests.helpers import APP_URL, Seeded, seed_tenant, set_context

PASSWORD = "correct horse battery staple"  # noqa: S105 - test-only value
TEST_REDIS = "redis://localhost:6379/15"


def _settings(**overrides: object) -> Settings:
    base: dict[str, object] = {
        "app_env": "test",
        "database_url": APP_URL,
        "redis_url": TEST_REDIS,
        "session_cookie_secure": False,  # TestClient talks plain http
    }
    return Settings(**{**base, **overrides})  # type: ignore[arg-type]


@pytest.fixture
def r() -> Iterator[redis.Redis]:
    client = redis.Redis.from_url(TEST_REDIS, decode_responses=True)
    client.flushdb()
    yield client
    client.flushdb()
    client.close()


@pytest.fixture
def client(r: redis.Redis) -> Iterator[TestClient]:
    with TestClient(create_app(_settings())) as c:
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
    _update_user(
        owner,
        t,
        "UPDATE users SET password_hash = %s, employee_id = 'OP29' WHERE id = %s",
        (hash_password(PASSWORD), t.user_id),
    )
    return t


def _sign_in(
    client: TestClient, identifier: str, password: str = PASSWORD, **extra: str
) -> httpx2.Response:
    return client.post(
        "/auth/sign-in", json={"identifier": identifier, "password": password, **extra}
    )


def _audit_actions(owner: psycopg.Connection, t: Seeded) -> list[str]:
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        rows = owner.execute("SELECT action FROM audit_events ORDER BY occurred_at").fetchall()
    return [row[0] for row in rows]


def test_email_sign_in_sets_a_safe_cookie_and_me_shows_the_user(
    client: TestClient, tenant: Seeded
) -> None:
    resp = _sign_in(client, tenant.email.upper())  # email match is case-insensitive
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["user"]["id"] == str(tenant.user_id)
    assert body["tenant"]["id"] == str(tenant.tenant_id)
    assert [p["code"] for p in body["plants"]] == ["MNS"]

    cookie = resp.headers["set-cookie"].lower()
    assert "rq_session=" in cookie and "httponly" in cookie and "samesite=lax" in cookie
    assert "max-age=43200" in cookie  # 12 h

    me = client.get("/auth/me")
    assert me.status_code == 200 and me.json()["user"]["id"] == str(tenant.user_id)


def test_cookie_is_secure_outside_plain_http_tests(r: redis.Redis, tenant: Seeded) -> None:
    with TestClient(create_app(_settings(session_cookie_secure=True))) as c:
        resp = _sign_in(c, tenant.email)
    assert "secure" in resp.headers["set-cookie"].lower()


def _without_request_id(body: dict[str, dict[str, str]]) -> dict[str, str]:
    return {k: v for k, v in body["error"].items() if k != "request_id"}


def test_wrong_password_and_unknown_email_get_the_same_answer(
    client: TestClient, tenant: Seeded
) -> None:
    wrong = _sign_in(client, tenant.email, "not the password at all")
    unknown = _sign_in(client, "nobody@nowhere.example")
    assert wrong.status_code == unknown.status_code == 401
    assert (
        _without_request_id(wrong.json())
        == _without_request_id(unknown.json())
        == {
            "code": "invalid_credentials",
            "message": "That ID and password don't match.",
        }
    )
    assert "set-cookie" not in wrong.headers
    assert client.get("/auth/me").status_code == 401


def test_employee_id_needs_the_workspace_address(client: TestClient, tenant: Seeded) -> None:
    no_ws = _sign_in(client, "OP29")
    assert no_ws.status_code == 400 and no_ws.json()["error"]["code"] == "workspace_required"
    ok = _sign_in(client, "OP29", workspace=tenant.slug)
    assert ok.status_code == 200 and ok.json()["user"]["employee_id"] == "OP29"
    wrong_ws = _sign_in(client, "OP29", workspace="no-such-workspace")
    assert wrong_ws.status_code == 401


def test_five_wrong_tries_lock_the_account(
    client: TestClient, tenant: Seeded, owner: psycopg.Connection
) -> None:
    codes = [_sign_in(client, tenant.email, f"wrong-{i}").json()["error"]["code"] for i in range(5)]
    assert codes == ["invalid_credentials"] * 4 + ["locked"]
    still = _sign_in(client, tenant.email)  # right password, still locked
    assert still.status_code == 423 and "locked_until" in still.json()["error"]
    assert "auth.locked" in _audit_actions(owner, tenant)

    # Lock over: the right password works and the counter resets.
    _update_user(
        owner,
        tenant,
        "UPDATE users SET locked_until = now() - interval '1 second' WHERE id = %s",
        (tenant.user_id,),
    )
    assert _sign_in(client, tenant.email).status_code == 200
    with owner.transaction():
        set_context(owner, tenant.tenant_id, tenant.plant_ids)
        row = owner.execute(
            "SELECT failed_attempts, locked_until FROM users WHERE id = %s", (tenant.user_id,)
        ).fetchone()
    assert row == (0, None)


def test_sign_out_ends_the_session_everywhere_it_is_used(
    client: TestClient, tenant: Seeded, r: redis.Redis
) -> None:
    _sign_in(client, tenant.email)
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
    _sign_in(client, tenant.email)
    token = client.cookies.get("rq_session")
    assert token
    keys = r.keys("sess:*")
    assert len(keys) == 1 and token not in keys[0]
    assert 0 < r.ttl(keys[0]) <= 30 * 60  # idle window


def test_session_hard_limit_is_12_hours(client: TestClient, tenant: Seeded, r: redis.Redis) -> None:
    _sign_in(client, tenant.email)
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
    resp = _sign_in(client, tenant.email)
    assert resp.status_code == 403 and resp.json()["error"]["code"] == "no_plant"

    _update_user(
        owner, tenant, "UPDATE users SET state = 'suspended' WHERE id = %s", (tenant.user_id,)
    )
    resp = _sign_in(client, tenant.email)
    assert resp.status_code == 403 and resp.json()["error"]["code"] == "access_paused"


def test_every_attempt_is_audited(
    client: TestClient, tenant: Seeded, owner: psycopg.Connection
) -> None:
    _sign_in(client, tenant.email, "wrong password here")
    _sign_in(client, tenant.email)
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
    assert row == ("user", tenant.user_id, "wrong_password", True)
