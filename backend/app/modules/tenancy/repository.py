"""SQL for the tenancy module's own tables (tenant-scoped)."""

import uuid

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.tenancy.models import Membership, Plant, Tenant


async def tenant_for_slug(session: AsyncSession, slug: str) -> uuid.UUID | None:
    """Pre-sign-in: workspace address (acme.ruveqalabs.com -> 'acme') to tenant id, via the
    narrow auth_tenant_by_slug() function. Needed for employee-ID sign-in."""
    result = await session.execute(text("SELECT auth_tenant_by_slug(:slug)"), {"slug": slug})
    tenant_id: uuid.UUID | None = result.scalar_one()
    return tenant_id


async def get_tenant(session: AsyncSession) -> Tenant | None:
    """The tenant of the current context (RLS shows exactly one or none)."""
    return (await session.execute(select(Tenant))).scalar_one_or_none()


async def roles_by_plant(session: AsyncSession, user_id: uuid.UUID) -> dict[uuid.UUID, list[str]]:
    rows = await session.execute(
        select(Membership.plant_id, Membership.roles)
        .where(Membership.user_id == user_id)
        .order_by(Membership.plant_id)
    )
    return {plant_id: list(roles) for plant_id, roles in rows.tuples()}


async def plants_by_id(session: AsyncSession, plant_ids: list[uuid.UUID]) -> list[Plant]:
    rows = await session.execute(select(Plant).where(Plant.id.in_(plant_ids)).order_by(Plant.code))
    return list(rows.scalars())


async def members(
    session: AsyncSession, plant_ids: list[uuid.UUID]
) -> list[tuple[uuid.UUID, uuid.UUID, list[str]]]:
    """(user, plant, roles) for every membership in these plants."""
    rows = await session.execute(
        select(Membership.user_id, Membership.plant_id, Membership.roles).where(
            Membership.plant_id.in_(plant_ids)
        )
    )
    return [(u, p, list(r)) for u, p, r in rows]
