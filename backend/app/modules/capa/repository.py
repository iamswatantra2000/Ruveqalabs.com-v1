"""SQL for the capa module's own tables (tenant-scoped)."""

import uuid
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.capa.models import CapaAction


async def for_ncr(session: AsyncSession, ncr_id: uuid.UUID) -> list[CapaAction]:
    rows = await session.execute(
        select(CapaAction).where(CapaAction.ncr_id == ncr_id).order_by(CapaAction.position)
    )
    return list(rows.scalars())


async def for_ncrs(session: AsyncSession, ncr_ids: list[uuid.UUID]) -> list[CapaAction]:
    rows = await session.execute(
        select(CapaAction)
        .where(CapaAction.ncr_id.in_(ncr_ids))
        .order_by(CapaAction.ncr_id, CapaAction.position)
    )
    return list(rows.scalars())


async def owners(session: AsyncSession, plant_id: uuid.UUID) -> set[str]:
    rows = await session.execute(
        select(CapaAction.owner).where(CapaAction.plant_id == plant_id).distinct()
    )
    return set(rows.scalars())


async def late(session: AsyncSession, plant_id: uuid.UUID, today: date) -> list[CapaAction]:
    rows = await session.execute(
        select(CapaAction).where(
            CapaAction.plant_id == plant_id,
            CapaAction.status == "open",
            CapaAction.due_on < today,
        )
    )
    return list(rows.scalars())


async def next_position(session: AsyncSession, ncr_id: uuid.UUID) -> int:
    n = await session.scalar(
        select(func.coalesce(func.max(CapaAction.position), -1)).where(CapaAction.ncr_id == ncr_id)
    )
    return int(n if n is not None else -1) + 1


async def get(
    session: AsyncSession, action_id: uuid.UUID, *, lock: bool = False
) -> CapaAction | None:
    return await session.get(CapaAction, action_id, with_for_update=lock)


async def insert(session: AsyncSession, action: CapaAction) -> CapaAction:
    session.add(action)
    await session.flush()
    await session.refresh(action)
    return action


async def delete(session: AsyncSession, action: CapaAction) -> None:
    await session.delete(action)
    await session.flush()
