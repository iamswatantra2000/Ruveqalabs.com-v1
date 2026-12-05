"""HTTP routes for the identity module."""

from datetime import datetime

from fastapi import APIRouter, Request, Response, status

from app.core.db import tenant_transaction
from app.core.deps import ClientIpDep, SessionsDep, SettingsDep
from app.core.permissions import Access, permissions
from app.modules.identity import repository
from app.modules.identity.schemas import Me, PlantOut, SessionOut, SignInRequest, TenantOut, UserOut
from app.modules.identity.service import (
    NOT_SIGNED_IN,
    CurrentSession,
    SessionStoreDep,
    context_of,
    roles_in,
    sign_in,
    sign_out,
)
from app.modules.tenancy import service as tenancy
from app.modules.tenancy.service import PlantInfo

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/sign-in", response_model=Me)
async def post_sign_in(
    body: SignInRequest,
    response: Response,
    sessions: SessionsDep,
    store: SessionStoreDep,
    settings: SettingsDep,
    ip: ClientIpDep,
) -> Me:
    signed_in = await sign_in(
        sessions,
        store,
        settings,
        identifier=body.identifier,
        password=body.password,
        workspace=body.workspace,
        ip=ip,
    )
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
        roles=sorted(roles),
        permissions={
            a.value: "do" if got is Access.DO else "view" for a, got in permissions(roles).items()
        },
    )
