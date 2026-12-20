"""Public interface of the identity module; the only thing other modules may import."""

import logging
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Annotated

from fastapi import Depends, Request
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.db import Sessions, tenant_transaction, unscoped_transaction
from app.core.deps import RedisDep, SettingsDep
from app.core.errors import AppError
from app.core.permissions import Access, Action, Role, allows, parse_roles
from app.core.tenancy import TenantContext
from app.modules.audit import service as audit
from app.modules.identity import employee_ids, repository
from app.modules.identity.sessions import Session, SessionStore
from app.modules.tenancy import service as tenancy

log = logging.getLogger("ruveqalabs.identity")

# One message for every unknown or mistyped Employee ID (Auth: never say more than that).
INVALID = AppError(
    401,
    "invalid_employee_id",
    "We don't recognise that Employee ID. Check it and try again, or ask your admin.",
)
TOO_MANY_TRIES = AppError(
    429,
    "too_many_tries",
    "Too many wrong Employee IDs from this device. Wait 15 minutes, or ask your admin.",
)
USER_NOT_FOUND = AppError(404, "user_not_found", "That person isn't in your plants.")
ACCESS_PAUSED = AppError(403, "access_paused", "Your access is paused. Contact your admin.")
NO_PLANT = AppError(403, "no_plant", "You don't have a plant yet. Your admin can add you to one.")
NOT_SIGNED_IN = AppError(401, "not_signed_in", "Your session has ended. Sign in again.")
FORBIDDEN = AppError(
    403, "forbidden", "Your role doesn't allow this here. Ask your admin if you need it."
)


def session_store(redis: RedisDep, settings: SettingsDep) -> SessionStore:
    return SessionStore(
        redis,
        idle=timedelta(minutes=settings.session_idle_minutes),
        max_age=timedelta(hours=settings.session_max_hours),
    )


SessionStoreDep = Annotated[SessionStore, Depends(session_store)]


@dataclass(frozen=True, slots=True)
class SignedIn:
    token: str
    session: Session


def _ip_key(ip: str) -> str:
    return f"signin_fail:{ip}"


async def _check_ip(redis: Redis, settings: Settings, ip: str | None) -> None:
    if ip and int(await redis.get(_ip_key(ip)) or 0) >= settings.sign_in_ip_attempts:
        raise TOO_MANY_TRIES


async def _count_failure(redis: Redis, settings: Settings, ip: str | None) -> None:
    if not ip:
        return
    key = _ip_key(ip)
    if await redis.incr(key) == 1:
        await redis.expire(key, settings.sign_in_ip_window_minutes * 60)


async def sign_in(
    sessions: Sessions,
    store: SessionStore,
    settings: Settings,
    redis: Redis,
    *,
    employee_id: str,
    ip: str | None,
) -> SignedIn:
    """Sign in with a Ruveqalabs Employee ID alone (ADR-012). The ID is issued, never chosen,
    so it carries 60 random bits; wrong tries are capped per IP because a wrong ID names nobody
    to lock."""
    await _check_ip(redis, settings, ip)
    normalized = employee_ids.normalize(employee_id)
    if normalized is None:
        await _count_failure(redis, settings, ip)
        raise INVALID
    login_digest = employee_ids.digest(normalized, settings.login_id_pepper)

    # 1. Which tenant? Before sign-in RLS hides everything, so ask the narrow lookup function.
    async with unscoped_transaction(sessions) as s:
        tenant_id = await repository.tenant_for_login_id(s, login_digest)
    if tenant_id is None:
        await _count_failure(redis, settings, ip)
        log.info("sign-in failed", extra={"reason": "unknown_employee_id"})
        raise INVALID

    # 2. Check the person inside that tenant. Outcomes are written first, raised after commit,
    #    so the audit rows of refused sign-ins are never rolled back.
    outcome: AppError | None = None
    roles: dict[uuid.UUID, list[str]] = {}
    user_id: uuid.UUID | None = None
    async with tenant_transaction(sessions, TenantContext.of(tenant_id)) as s:
        tenant = await tenancy.current_tenant(s)
        user = await repository.find_by_login_id(s, login_digest)

        async def record(action: str, actor: uuid.UUID, data: dict[str, str]) -> None:
            await audit.record(
                s,
                tenant_id=tenant_id,
                action=action,
                entity_type="user",
                entity_id=actor,
                actor_type="user",
                actor_id=actor,
                data=data,
                ip=ip,
            )

        if user is None:  # issued and replaced between the two lookups
            outcome = INVALID
        elif (
            tenant is None
            or tenant.status != "active"
            or user.state in ("suspended", "deactivated")
        ):
            outcome = ACCESS_PAUSED
            await record("auth.sign_in.failed", user.id, {"reason": "access_paused"})
        else:
            roles = await tenancy.roles_by_plant(s, user.id)
            if not roles:
                outcome = NO_PLANT
                await record("auth.sign_in.failed", user.id, {"reason": "no_plant"})
            else:
                user_id = user.id
                await record("auth.sign_in.succeeded", user.id, {"method": "employee_id"})

    if outcome is not None:
        if outcome is INVALID:
            await _count_failure(redis, settings, ip)
        raise outcome
    assert user_id is not None
    token = await store.create(user_id=user_id, tenant_id=tenant_id, roles=roles)
    session = await store.get(token)
    assert session is not None
    return SignedIn(token, session)


@dataclass(frozen=True, slots=True)
class IssuedId:
    employee_id: str  # plain, formatted; shown once and never stored
    hint: str
    issued_at: datetime


async def issue_employee_id(
    session: AsyncSession,
    settings: Settings,
    *,
    tenant_id: uuid.UUID,
    user_id: uuid.UUID,
    actor_id: uuid.UUID | None,
    ip: str | None = None,
) -> IssuedId:
    """Issue (or replace) a person's Employee ID inside the caller's tenant transaction. The old
    ID stops working at once; the caller should also end the person's sessions."""
    plain = employee_ids.generate()
    normalized = employee_ids.normalize(plain)
    assert normalized is not None
    hint = employee_ids.hint(normalized)
    issued_at = await repository.set_login_id(
        session, user_id, employee_ids.digest(normalized, settings.login_id_pepper), hint
    )
    await audit.record(
        session,
        tenant_id=tenant_id,
        action="auth.employee_id.issued",
        entity_type="user",
        entity_id=user_id,
        actor_type="user" if actor_id else "system",
        actor_id=actor_id,
        data={"hint": hint},
        ip=ip,
    )
    return IssuedId(plain, hint, issued_at)


async def sign_out(sessions: Sessions, store: SessionStore, token: str, ip: str | None) -> None:
    session = await store.get(token)
    await store.delete(token)
    if session is None:
        return
    async with tenant_transaction(
        sessions, TenantContext.of(session.tenant_uuid, session.plant_uuids)
    ) as s:
        await audit.record(
            s,
            tenant_id=session.tenant_uuid,
            action="auth.signed_out",
            entity_type="user",
            entity_id=session.user_uuid,
            actor_type="user",
            actor_id=session.user_uuid,
            ip=ip,
        )


async def require_session(
    request: Request, store: SessionStoreDep, settings: SettingsDep
) -> Session:
    """Dependency for every signed-in endpoint. Other modules use CurrentSession."""
    token = request.cookies.get(settings.session_cookie_name)
    session = await store.get(token) if token else None
    if session is None:
        raise NOT_SIGNED_IN
    return session


CurrentSession = Annotated[Session, Depends(require_session)]


def context_of(session: Session) -> TenantContext:
    """The RLS context for a signed-in request: the session's tenant and plants."""
    return TenantContext.of(session.tenant_uuid, session.plant_uuids)


def roles_in(session: Session, plant_id: uuid.UUID) -> frozenset[Role]:
    """The roles a signed-in user holds in one plant (none if they are not assigned there)."""
    return parse_roles(session.roles.get(str(plant_id), ()))


@dataclass(frozen=True, slots=True)
class Actor:
    """A signed-in user cleared by a guard. `plant_ids` are the plants where their roles give
    the required right; an endpoint that acts on a specific plant must call `check_plant`."""

    session: Session
    plant_ids: tuple[uuid.UUID, ...]

    @property
    def user_id(self) -> uuid.UUID:
        return self.session.user_uuid

    @property
    def tenant_id(self) -> uuid.UUID:
        return self.session.tenant_uuid

    def check_plant(self, plant_id: uuid.UUID) -> None:
        if plant_id not in self.plant_ids:
            raise FORBIDDEN


Guard = Callable[[Session], Awaitable[Actor]]
Right = tuple[Action, Access]


def require_any(*rights: Right) -> Guard:
    """Guard passing in each plant where at least one of `rights` is allowed. For rules the
    spec matrix has no row of their own, such as viewing NCRs (core/permissions.VIEW_NCRS)."""
    if not rights:
        raise ValueError("require_any needs at least one right")

    async def guard(session: CurrentSession) -> Actor:
        plants = tuple(
            p
            for p in session.plant_uuids
            if any(allows(roles_in(session, p), action, need) for action, need in rights)
        )
        if not plants:
            log.info("forbidden", extra={"rights": [f"{a.value}:{n.name}" for a, n in rights]})
            raise FORBIDDEN
        return Actor(session, plants)

    guard.required_action = rights  # type: ignore[attr-defined]
    return guard


def require(action: Action, need: Access = Access.DO) -> Guard:
    """Endpoint guard: `actor: Annotated[Actor, Depends(require(Action.RAISE_NCR))]`.

    401 without a session; 403 unless a role in at least one of the user's plants allows the
    action. Rights are per plant: a role held in plant A grants nothing in plant B.
    Every route outside /health and /auth must declare one (tests/unit/test_routes_guarded.py).
    """
    return require_any((action, need))


async def user_labels(session: AsyncSession, user_ids: list[uuid.UUID]) -> dict[uuid.UUID, str]:
    """Short labels (employee ID, else display name) for people shown on records. Call inside
    the caller's tenant transaction."""
    return await repository.labels(session, list(set(user_ids))) if user_ids else {}


@dataclass(frozen=True, slots=True)
class Contact:
    user_id: uuid.UUID
    name: str
    email: str


async def contacts(session: AsyncSession, user_ids: list[uuid.UUID]) -> list[Contact]:
    """Who can be emailed: people with an address whose access isn't paused or ended."""
    return [
        Contact(u.id, u.display_name, u.email)
        for u in await repository.list_by_ids(session, user_ids)
        if u.email and u.state == "active"
    ]
