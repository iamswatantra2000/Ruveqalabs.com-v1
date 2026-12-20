"""SQL for the ingestion module's own tables (tenant-scoped; callers pass a tenant transaction)."""

import uuid

from sqlalchemy import Integer, cast, func, select, text
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.ingestion.models import ImportJob, ImportLayout

PREFIX = "IMP-"


async def next_number(session: AsyncSession, tenant_id: uuid.UUID) -> str:
    """IMP-0001, IMP-0002 … per tenant. The advisory lock holds until commit."""
    await session.execute(
        text("SELECT pg_advisory_xact_lock(hashtextextended(:k, 0))"), {"k": f"imp:{tenant_id}"}
    )
    seq = func.substring(ImportJob.number, len(PREFIX) + 1)
    result = await session.execute(
        select(func.coalesce(func.max(cast(seq, Integer)), 0)).where(
            ImportJob.number.startswith(PREFIX), seq.regexp_match("^[0-9]+$")
        )
    )
    return f"{PREFIX}{int(result.scalar_one()) + 1:04d}"


async def active_with_sha(session: AsyncSession, sha256: str) -> ImportJob | None:
    """The newest import of the same bytes that still counts (not rolled back or discarded)."""
    result = await session.execute(
        select(ImportJob)
        .where(
            ImportJob.file_sha256 == sha256,
            ImportJob.status.not_in(("rolled_back", "discarded")),
        )
        .order_by(ImportJob.created_at.desc())
        .limit(1)
    )
    return result.scalar_one_or_none()


async def insert(session: AsyncSession, job: ImportJob) -> ImportJob:
    session.add(job)
    await session.flush()
    await session.refresh(job)
    return job


async def get(session: AsyncSession, job_id: uuid.UUID, *, lock: bool = False) -> ImportJob | None:
    stmt = select(ImportJob).where(ImportJob.id == job_id)
    if lock:
        stmt = stmt.with_for_update()
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def by_ids(session: AsyncSession, job_ids: list[uuid.UUID]) -> list[ImportJob]:
    result = await session.execute(select(ImportJob).where(ImportJob.id.in_(job_ids)))
    return list(result.scalars())


async def newest(session: AsyncSession, plant_ids: list[uuid.UUID], limit: int) -> list[ImportJob]:
    result = await session.execute(
        select(ImportJob)
        .where(ImportJob.plant_id.in_(plant_ids))
        .order_by(ImportJob.created_at.desc(), ImportJob.number.desc())
        .limit(limit)
    )
    return list(result.scalars())


async def last_loaded(
    session: AsyncSession, plant_ids: list[uuid.UUID]
) -> dict[uuid.UUID, ImportJob]:
    result = await session.execute(
        select(ImportJob)
        .where(ImportJob.plant_id.in_(plant_ids), ImportJob.status == "loaded")
        .order_by(ImportJob.plant_id, ImportJob.loaded_at.desc())
        .ext(distinct_on(ImportJob.plant_id))
    )
    return {j.plant_id: j for j in result.scalars()}


async def layouts(session: AsyncSession, plant_id: uuid.UUID) -> list[ImportLayout]:
    """A plant's saved layouts, newest first."""
    result = await session.execute(
        select(ImportLayout)
        .where(ImportLayout.plant_id == plant_id)
        .order_by(ImportLayout.updated_at.desc(), ImportLayout.id)
    )
    return list(result.scalars())


async def layout(session: AsyncSession, layout_id: uuid.UUID) -> ImportLayout | None:
    """One layout, locked: two people may answer for it at once."""
    result = await session.execute(
        select(ImportLayout).where(ImportLayout.id == layout_id).with_for_update()
    )
    return result.scalar_one_or_none()


async def insert_layout(session: AsyncSession, row: ImportLayout) -> ImportLayout:
    session.add(row)
    await session.flush()
    return row
