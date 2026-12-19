"""Public interface of the tenancy module; the only thing other modules may import."""

import uuid
from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.tenancy import repository
from app.modules.tenancy.models import Plant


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
    serial_example: str | None = None
    staff_id_example: str | None = None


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
    return [_plant(p) for p in await repository.plants_by_id(session, plant_ids)]


def _plant(p: Plant) -> PlantInfo:
    return PlantInfo(p.id, p.code, p.name, p.time_zone, p.serial_example, p.staff_id_example)


async def lock_plant(
    session: AsyncSession, plant_id: uuid.UUID, *, to_change: bool = False
) -> PlantInfo:
    """The plant as it is now, held until commit. Loading data holds it as it is; changing a
    setting (`to_change`) waits for running loads, so no load ends with the old setting."""
    return _plant(await repository.lock_plant(session, plant_id, to_change=to_change))


async def update_plant(session: AsyncSession, plant_id: uuid.UUID, **values: str | None) -> None:
    """Set time_zone, serial_example or staff_id_example, after `lock_plant(to_change=True)`."""
    await repository.update_plant(session, plant_id, values)


async def staffed_plants(session: AsyncSession) -> list[uuid.UUID]:
    """Every plant of this tenant with at least one member, for jobs that act for nobody.
    Needs only the tenant in the context: plants themselves are hidden until they are named."""
    return await repository.staffed_plants(session)


async def members(
    session: AsyncSession, plant_ids: list[uuid.UUID]
) -> dict[uuid.UUID, dict[uuid.UUID, list[str]]]:
    """Who works in these plants: user id -> plant id -> roles. Only the plants asked for."""
    out: dict[uuid.UUID, dict[uuid.UUID, list[str]]] = {}
    for user_id, plant_id, roles in await repository.members(session, plant_ids):
        out.setdefault(user_id, {})[plant_id] = roles
    return out
