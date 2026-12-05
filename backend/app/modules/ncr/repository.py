"""SQL for the ncr module's own tables (tenant-scoped)."""

import uuid

from sqlalchemy import Integer, cast, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.ncr.models import Ncr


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


async def get(session: AsyncSession, ncr_id: uuid.UUID) -> Ncr | None:
    return await session.get(Ncr, ncr_id)
