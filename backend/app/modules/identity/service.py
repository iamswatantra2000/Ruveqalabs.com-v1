"""Public interface of the identity module; the only thing other modules may import."""

import logging
import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.db import Sessions, tenant_transaction, unscoped_transaction
from app.core.deps import RedisDep, SettingsDep
from app.core.errors import AppError
from app.core.permissions import Access, Action, Role, allows, parse_roles
from app.core.tenancy import TenantContext
from app.modules.audit import service as audit
from app.modules.identity import repository
from app.modules.identity.passwords import hash_password, needs_rehash, verify_password
from app.modules.identity.sessions import Session, SessionStore
from app.modules.tenancy import service as tenancy

log = logging.getLogger("ruveqalabs.identity")

# One message for unknown identifier and wrong password: sign-in never says which (Auth tab §5).
INVALID = AppError(401, "invalid_credentials", "That ID and password don't match.")
WORKSPACE_REQUIRED = AppError(
    400,
    "workspace_required",
    "Enter your company's workspace address first, for example acme.ruveqalabs.com.",
)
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


def _locked_error(until: datetime, settings: Settings) -> AppError:
    return AppError(
        423,
        "locked",
        f"Locked for {settings.lockout_minutes} minutes after {settings.lockout_attempts} wrong "
        "tries. Your admin can unlock it now.",
        {"locked_until": until.isoformat()},
    )


async def sign_in(
    sessions: Sessions,
    store: SessionStore,
    settings: Settings,
    *,
    identifier: str,
    password: str,
    workspace: str | None,
    ip: str | None,
) -> SignedIn:
    ident = identifier.strip()

    # 1. Which tenant? Before sign-in RLS hides everything, so ask the narrow lookup functions.
    async with unscoped_transaction(sessions) as s:
        if "@" in ident:
            tenant_id = await repository.tenant_for_email(s, ident)
        elif workspace:
            tenant_id = await tenancy.tenant_for_slug(s, workspace)
        else:
            raise WORKSPACE_REQUIRED
    if tenant_id is None:
        verify_password(None, password)  # same cost as a real check
        log.info("sign-in failed", extra={"reason": "unknown_identifier"})
        raise INVALID

    # 2. Check the password inside that tenant. Outcomes are written first, raised after commit,
    #    so failed attempts, lockouts and their audit rows are never rolled back.
    outcome: AppError | None = None
    roles: dict[uuid.UUID, list[str]] = {}
    user_id: uuid.UUID | None = None
    now = datetime.now(UTC)
    async with tenant_transaction(sessions, TenantContext.of(tenant_id)) as s:
        tenant = await tenancy.current_tenant(s)
        user = await repository.find_by_identifier(s, ident)

        async def fail(reason: str, error: AppError, actor: uuid.UUID | None = None) -> None:
            nonlocal outcome
            outcome = error
            await audit.record(
                s,
                tenant_id=tenant_id,
                action="auth.sign_in.failed",
                entity_type="user",
                entity_id=actor,
                actor_type="user" if actor else "system",
                actor_id=actor,
                data={"reason": reason},
                ip=ip,
            )

        if user is None:
            verify_password(None, password)
            await fail("unknown_identifier", INVALID)
        elif (
            tenant is None
            or tenant.status != "active"
            or user.state in ("suspended", "deactivated")
        ):
            await fail("access_paused", ACCESS_PAUSED, user.id)
        elif user.locked_until is not None and user.locked_until > now:
            await fail("locked", _locked_error(user.locked_until, settings), user.id)
        elif not verify_password(user.password_hash, password):
            lock_expired = user.locked_until is not None and user.locked_until <= now
            attempts = (0 if lock_expired else user.failed_attempts) + 1
            locked_until = None
            if attempts >= settings.lockout_attempts:
                locked_until = now + timedelta(minutes=settings.lockout_minutes)
            await repository.set_attempts(s, user.id, attempts, locked_until)
            if locked_until:
                await audit.record(
                    s,
                    tenant_id=tenant_id,
                    action="auth.locked",
                    entity_type="user",
                    entity_id=user.id,
                    actor_type="system",
                    data={"until": locked_until.isoformat()},
                    ip=ip,
                )
                await fail("wrong_password", _locked_error(locked_until, settings), user.id)
            else:
                await fail("wrong_password", INVALID, user.id)
        else:
            roles = await tenancy.roles_by_plant(s, user.id)
            if not roles:
                await fail("no_plant", NO_PLANT, user.id)
            else:
                user_id = user.id
                if user.failed_attempts or user.locked_until:
                    await repository.set_attempts(s, user.id, 0, None)
                if user.password_hash and needs_rehash(user.password_hash):
                    await repository.set_password_hash(s, user.id, hash_password(password))
                await audit.record(
                    s,
                    tenant_id=tenant_id,
                    action="auth.sign_in.succeeded",
                    entity_type="user",
                    entity_id=user.id,
                    actor_type="user",
                    actor_id=user.id,
                    data={"method": "password", "device": "laptop"},
                    ip=ip,
                )

    if outcome is not None:
        raise outcome
    assert user_id is not None
    token = await store.create(user_id=user_id, tenant_id=tenant_id, roles=roles)
    session = await store.get(token)
    assert session is not None
    return SignedIn(token, session)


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
