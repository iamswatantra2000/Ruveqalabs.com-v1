"""SQL for the ncr module's own tables (tenant-scoped)."""

import uuid

from sqlalchemy import Integer, cast, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.ncr.models import ContainmentTask, Ncr, NcrItem


async def lock_number_series(session: AsyncSession, key: str) -> None:
    """Serialise number allocation for one series (tenant, plant, year) until commit."""
    await session.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:k, 0))"), {"k": key})


async def last_sequence(session: AsyncSession, prefix: str) -> int:
    """Highest trailing number among NCRs numbered `prefix` + digits; 0 if none."""
    seq = func.substring(Ncr.number, len(prefix) + 1)
    result = await session.execute(
        select(func.coalesce(func.max(cast(seq, Integer)), 0)).where(
            Ncr.number.startswith(prefix, autoescape=True),
            seq.regexp_match("^[0-9]+$"),
        )
    )
    last: int = result.scalar_one()
    return last


async def insert(session: AsyncSession, ncr: Ncr) -> Ncr:
    session.add(ncr)
    await session.flush()
    await session.refresh(ncr)
    return ncr


async def newest(session: AsyncSession, plant_ids: list[uuid.UUID], limit: int) -> list[Ncr]:
    rows = await session.execute(
        select(Ncr)
        .where(Ncr.plant_id.in_(plant_ids))
        .order_by(Ncr.created_at.desc(), Ncr.number.desc())
        .limit(limit)
    )
    return list(rows.scalars())


async def get(session: AsyncSession, ncr_id: uuid.UUID, *, lock: bool = False) -> Ncr | None:
    return await session.get(Ncr, ncr_id, with_for_update=lock)


async def add_all(session: AsyncSession, rows: list[NcrItem] | list[ContainmentTask]) -> None:
    session.add_all(rows)
    await session.flush()


async def items(session: AsyncSession, ncr_id: uuid.UUID) -> list[str]:
    rows = await session.execute(
        select(NcrItem.serial_no).where(NcrItem.ncr_id == ncr_id).order_by(NcrItem.position)
    )
    return list(rows.scalars())


async def item_counts(session: AsyncSession, ncr_ids: list[uuid.UUID]) -> dict[uuid.UUID, int]:
    rows = await session.execute(
        select(NcrItem.ncr_id, func.count())
        .where(NcrItem.ncr_id.in_(ncr_ids))
        .group_by(NcrItem.ncr_id)
    )
    return {r[0]: int(r[1]) for r in rows}


async def tasks(session: AsyncSession, ncr_id: uuid.UUID) -> list[ContainmentTask]:
    rows = await session.execute(
        select(ContainmentTask)
        .where(ContainmentTask.ncr_id == ncr_id)
        .order_by(ContainmentTask.position)
    )
    return list(rows.scalars())


async def get_task(session: AsyncSession, task_id: uuid.UUID) -> ContainmentTask | None:
    return await session.get(ContainmentTask, task_id, with_for_update=True)


async def floor_tasks(
    session: AsyncSession, plant_ids: list[uuid.UUID], limit: int
) -> list[tuple[ContainmentTask, Ncr]]:
    """Open tasks first (oldest NCR first), then the latest done ones."""
    rows = await session.execute(
        select(ContainmentTask, Ncr)
        .join(Ncr, Ncr.id == ContainmentTask.ncr_id)
        .where(ContainmentTask.plant_id.in_(plant_ids), ContainmentTask.kind == "sort")
        .order_by(
            (ContainmentTask.status == "done").asc(),
            ContainmentTask.done_at.desc().nulls_last(),
            Ncr.contained_at.asc(),
            ContainmentTask.position,
        )
        .limit(limit)
    )
    return [(r[0], r[1]) for r in rows]
