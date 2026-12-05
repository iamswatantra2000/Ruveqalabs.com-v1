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


async def tenant_for_slug(session: AsyncSession, slug: str) -> uuid.UUID | None:
    return await repository.tenant_for_slug(session, slug)


async def current_tenant(session: AsyncSession) -> TenantInfo | None:
    t = await repository.get_tenant(session)
    return TenantInfo(t.id, t.slug, t.name, t.status) if t else None


async def plant_ids_for_user(session: AsyncSession, user_id: uuid.UUID) -> list[uuid.UUID]:
    """The plants a user may see = their memberships. Feeds app.plant_ids for RLS."""
    return await repository.plant_ids_for_user(session, user_id)


async def plants(session: AsyncSession, plant_ids: list[uuid.UUID]) -> list[PlantInfo]:
    return [
        PlantInfo(p.id, p.code, p.name) for p in await repository.plants_by_id(session, plant_ids)
    ]
