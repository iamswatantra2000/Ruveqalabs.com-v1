"""T0.7: the endpoint guard. Rights are per plant; 401 without a session, 403 without the right.

The user is QE in plant MNS and auditor in plant PUN.
"""

import uuid
from collections.abc import Iterator
from typing import Annotated

import psycopg
import pytest
import redis
from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient

from app.core.permissions import Access, Action
from app.main import create_app
from app.modules.identity.passwords import hash_password
from app.modules.identity.service import Actor, require
from tests.helpers import PASSWORD, Seeded, api_settings, seed_tenant, set_context

router = APIRouter(prefix="/t")


@router.post("/ncrs/{plant_id}")
async def raise_ncr(
    plant_id: uuid.UUID, actor: Annotated[Actor, Depends(require(Action.RAISE_NCR))]
) -> dict[str, str]:
    actor.check_plant(plant_id)
    return {"ok": "raised"}


@router.post("/approve")
async def approve(actor: Annotated[Actor, Depends(require(Action.APPROVE_8D))]) -> None: ...


@router.get("/8d")
async def view_8d(
    actor: Annotated[Actor, Depends(require(Action.INVESTIGATE_8D, Access.VIEW))],
) -> list[str]:
    return sorted(str(p) for p in actor.plant_ids)


@pytest.fixture
def tenant(owner: psycopg.Connection) -> Seeded:
    t = seed_tenant(owner, ("MNS", "PUN"))
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        owner.execute(
            "UPDATE users SET password_hash = %s WHERE id = %s",
            (hash_password(PASSWORD), t.user_id),
        )
        owner.execute(
            "UPDATE memberships SET roles = ARRAY['auditor'] WHERE plant_id = %s",
            (t.plants["PUN"],),
        )
    return t


@pytest.fixture
def client(r: redis.Redis) -> Iterator[TestClient]:
    app = create_app(api_settings())
    app.include_router(router)
    with TestClient(app) as c:
        yield c


@pytest.fixture
def signed_in(client: TestClient, tenant: Seeded) -> TestClient:
    resp = client.post("/auth/sign-in", json={"identifier": tenant.email, "password": PASSWORD})
    assert resp.status_code == 200, resp.text
    return client


def _code(resp: object) -> tuple[int, str | None]:
    status: int = resp.status_code  # type: ignore[attr-defined]
    body = resp.json() if status >= 400 else {}  # type: ignore[attr-defined]
    return status, body.get("error", {}).get("code")


def test_no_session_is_401(client: TestClient) -> None:
    assert _code(client.post("/t/approve")) == (401, "not_signed_in")


def test_a_role_without_the_action_is_403(signed_in: TestClient) -> None:
    resp = signed_in.post("/t/approve")
    assert _code(resp) == (403, "forbidden")
    assert resp.json()["error"]["message"].startswith("Your role doesn't allow this")


def test_rights_are_per_plant(signed_in: TestClient, tenant: Seeded) -> None:
    mns, pun = tenant.plants["MNS"], tenant.plants["PUN"]
    assert signed_in.post(f"/t/ncrs/{mns}").status_code == 200  # QE here
    assert _code(signed_in.post(f"/t/ncrs/{pun}")) == (403, "forbidden")  # only auditor here
    assert _code(signed_in.post(f"/t/ncrs/{uuid.uuid4()}")) == (403, "forbidden")  # not assigned


def test_view_access_is_enough_for_view_endpoints(signed_in: TestClient, tenant: Seeded) -> None:
    resp = signed_in.get("/t/8d")
    assert resp.status_code == 200
    assert resp.json() == sorted(str(p) for p in tenant.plant_ids)  # QE: do; auditor: view


def test_me_shows_roles_and_permissions_per_plant(signed_in: TestClient) -> None:
    plants = {p["code"]: p for p in signed_in.get("/auth/me").json()["plants"]}
    assert plants["MNS"]["roles"] == ["quality_engineer"]
    assert plants["MNS"]["permissions"]["raise_ncr"] == "do"
    assert "approve_8d" not in plants["MNS"]["permissions"]
    assert plants["PUN"]["roles"] == ["auditor"]
    assert plants["PUN"]["permissions"]["approve_8d"] == "view"
    assert "raise_ncr" not in plants["PUN"]["permissions"]


def test_database_rejects_unknown_roles(owner: psycopg.Connection, tenant: Seeded) -> None:
    with pytest.raises(psycopg.errors.CheckViolation, match="roles_known"), owner.transaction():
        set_context(owner, tenant.tenant_id, tenant.plant_ids)
        owner.execute(
            "UPDATE memberships SET roles = ARRAY['quality_engineer', 'superuser'] "
            "WHERE user_id = %s",
            (tenant.user_id,),
        )
