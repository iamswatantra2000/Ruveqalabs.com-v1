"""Public interface of the tenancy module; the only thing other modules may import."""

import uuid
from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.tenancy import repository


@dataclass(frozen=True, slots=True)
class TenantInfo:
    id: uuid.UUID
    slug: str
    name: str
    status: str


@dataclass(frozen=True, slots=True)
class PlantInfo:
    id: uuid.UUID
    code: str
    name: str
    time_zone: str


async def tenant_for_slug(session: AsyncSession, slug: str) -> uuid.UUID | None:
    return await repository.tenant_for_slug(session, slug)


async def current_tenant(session: AsyncSession) -> TenantInfo | None:
    t = await repository.get_tenant(session)
    return TenantInfo(t.id, t.slug, t.name, t.status) if t else None


async def roles_by_plant(session: AsyncSession, user_id: uuid.UUID) -> dict[uuid.UUID, list[str]]:
    """The user's memberships: plant id -> role names held there. The keys are the plants the
    user may see (app.plant_ids for RLS); the roles feed the permission guard."""
    return await repository.roles_by_plant(session, user_id)


async def plants(session: AsyncSession, plant_ids: list[uuid.UUID]) -> list[PlantInfo]:
    return [
        PlantInfo(p.id, p.code, p.name, p.time_zone)
        for p in await repository.plants_by_id(session, plant_ids)
    ]


async def members(
    session: AsyncSession, plant_ids: list[uuid.UUID]
) -> dict[uuid.UUID, dict[uuid.UUID, list[str]]]:
    """Who works in these plants: user id -> plant id -> roles. Only the plants asked for."""
    out: dict[uuid.UUID, dict[uuid.UUID, list[str]]] = {}
    for user_id, plant_id, roles in await repository.members(session, plant_ids):
        out.setdefault(user_id, {})[plant_id] = roles
    return out
