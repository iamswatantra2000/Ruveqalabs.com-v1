"""HTTP routes for the identity module."""

import uuid
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status

from app.core.db import tenant_transaction
from app.core.deps import ClientIpDep, RedisDep, SessionsDep, SettingsDep
from app.core.permissions import Access, Action, permissions
from app.modules.identity import repository
from app.modules.identity.schemas import (
    IssuedEmployeeId,
    Me,
    PeopleOut,
    PersonOut,
    PersonPlant,
    PlantOut,
    SessionOut,
    SignInRequest,
    TenantOut,
    UserOut,
)
from app.modules.identity.service import (
    NOT_SIGNED_IN,
    USER_NOT_FOUND,
    Actor,
    CurrentSession,
    SessionStoreDep,
    context_of,
    issue_employee_id,
    require,
    roles_in,
    sign_in,
    sign_out,
)
from app.modules.tenancy import service as tenancy
from app.modules.tenancy.service import PlantInfo

router = APIRouter(prefix="/auth", tags=["auth"])
users_router = APIRouter(prefix="/users", tags=["users"])


@router.post("/sign-in", response_model=Me)
async def post_sign_in(
    body: SignInRequest,
    response: Response,
    sessions: SessionsDep,
    store: SessionStoreDep,
    settings: SettingsDep,
    redis: RedisDep,
    ip: ClientIpDep,
) -> Me:
    signed_in = await sign_in(sessions, store, settings, redis, employee_id=body.employee_id, ip=ip)
    response.set_cookie(
        settings.session_cookie_name,
        signed_in.token,
        max_age=settings.session_max_hours * 3600,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
        path="/",
    )
    return await _me(sessions, signed_in.session)


@router.post("/sign-out", status_code=status.HTTP_204_NO_CONTENT)
async def post_sign_out(
    request: Request,
    response: Response,
    sessions: SessionsDep,
    store: SessionStoreDep,
    settings: SettingsDep,
    ip: ClientIpDep,
) -> None:
    token = request.cookies.get(settings.session_cookie_name)
    if token:
        await sign_out(sessions, store, token, ip)
    response.delete_cookie(
        settings.session_cookie_name,
        path="/",
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
    )


@router.get("/me", response_model=Me)
async def get_me(session: CurrentSession, sessions: SessionsDep) -> Me:
    return await _me(sessions, session)


@users_router.get("", response_model=PeopleOut)
async def get_people(
    actor: Annotated[Actor, Depends(require(Action.MANAGE_USERS, Access.VIEW))],
    sessions: SessionsDep,
) -> PeopleOut:
    """Everyone in the plants the viewer manages (or may view), with their Employee ID status.
    Memberships in other plants are left out."""
    plant_ids = list(actor.plant_ids)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        by_user = await tenancy.members(s, plant_ids)
        codes = {p.id: p.code for p in await tenancy.plants(s, plant_ids)}
        users = await repository.list_by_ids(s, list(by_user))
    return PeopleOut(
        items=[
            PersonOut(
                id=u.id,
                display_name=u.display_name,
                email=u.email,
                employee_id=u.employee_id,
                state=u.state,
                plants=[
                    PersonPlant(plant_id=p, plant_code=codes[p], roles=sorted(r))
                    for p, r in sorted(by_user[u.id].items(), key=lambda pr: codes[pr[0]])
                ],
                login_id_hint=u.login_id_hint,
                login_id_issued_at=u.login_id_issued_at,
            )
            for u in users
        ]
    )


@users_router.post("/{user_id}/employee-id", response_model=IssuedEmployeeId)
async def post_issue_employee_id(
    user_id: uuid.UUID,
    response: Response,
    actor: Annotated[Actor, Depends(require(Action.MANAGE_USERS))],
    sessions: SessionsDep,
    store: SessionStoreDep,
    settings: SettingsDep,
    ip: ClientIpDep,
) -> IssuedEmployeeId:
    """Issue or replace a person's Employee ID. Admins only, and only for people in one of the
    admin's plants. The old ID and every open session of that person end at once."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        target = await repository.get(s, user_id)
        target_plants = set(await tenancy.roles_by_plant(s, user_id)) if target else set()
        if not target_plants & set(actor.plant_ids):
            raise USER_NOT_FOUND
        issued = await issue_employee_id(
            s,
            settings,
            tenant_id=actor.tenant_id,
            user_id=user_id,
            actor_id=actor.user_id,
            ip=ip,
        )
    await store.delete_all_for_user(user_id)
    response.headers["Cache-Control"] = "no-store"
    return IssuedEmployeeId(
        user_id=user_id,
        employee_id=issued.employee_id,
        hint=issued.hint,
        issued_at=issued.issued_at,
    )


async def _me(sessions: SessionsDep, session: CurrentSession) -> Me:
    async with tenant_transaction(sessions, context_of(session)) as s:
        user = await repository.get(s, session.user_uuid)
        tenant = await tenancy.current_tenant(s)
        plants = await tenancy.plants(s, list(session.plant_uuids))
    if user is None or tenant is None:
        raise NOT_SIGNED_IN
    return Me(
        user=UserOut(
            id=user.id,
            display_name=user.display_name,
            email=user.email,
            employee_id=user.employee_id,
        ),
        tenant=TenantOut(id=tenant.id, slug=tenant.slug, name=tenant.name),
        plants=[_plant_out(session, p) for p in plants],
        session=SessionOut(
            device_type=session.device_type,
            signed_with=session.signed_with,
            created_at=datetime.fromisoformat(session.created_at),
        ),
    )


def _plant_out(session: CurrentSession, plant: PlantInfo) -> PlantOut:
    roles = roles_in(session, plant.id)
    return PlantOut(
        id=plant.id,
        code=plant.code,
        name=plant.name,
        time_zone=plant.time_zone,
        roles=sorted(roles),
        permissions={
            a.value: "do" if got is Access.DO else "view" for a, got in permissions(roles).items()
        },
    )
