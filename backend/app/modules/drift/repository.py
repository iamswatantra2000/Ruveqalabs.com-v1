"""SQL for the drift module's own tables (tenant-scoped; callers pass a tenant transaction)."""

import uuid

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.drift.models import DriftCheck, DriftWarning


async def ask(session: AsyncSession, tenant_id: uuid.UUID, plant_id: uuid.UUID) -> None:
    row = insert(DriftCheck).values(tenant_id=tenant_id, plant_id=plant_id, waiting=True)
    await session.execute(
        row.on_conflict_do_update(
            index_elements=["tenant_id", "plant_id"], set_={"waiting": True, "tried_at": None}
        )
    )


async def check(
    session: AsyncSession, plant_id: uuid.UUID, *, lock: bool = False
) -> DriftCheck | None:
    """`lock` holds it until commit: a load that ends meanwhile waits, then asks again."""
    q = select(DriftCheck).where(DriftCheck.plant_id == plant_id)
    rows = await session.execute(q.with_for_update() if lock else q)
    return rows.scalar_one_or_none()


async def checks(session: AsyncSession, plant_ids: list[uuid.UUID]) -> dict[uuid.UUID, DriftCheck]:
    rows = await session.execute(select(DriftCheck).where(DriftCheck.plant_id.in_(plant_ids)))
    return {r.plant_id: r for r in rows.scalars()}


async def standing(session: AsyncSession, plant_id: uuid.UUID) -> list[DriftWarning]:
    """Open and checked warnings of one plant, oldest first, held until commit."""
    rows = await session.execute(
        select(DriftWarning)
        .where(DriftWarning.plant_id == plant_id, DriftWarning.status != "removed")
        .order_by(DriftWarning.started_at, DriftWarning.id)
        .with_for_update()
    )
    return list(rows.scalars())


async def warnings(
    session: AsyncSession, plant_ids: list[uuid.UUID], status: str, limit: int
) -> list[DriftWarning]:
    """Open: the newest drift first, those that go on before those that ended. Checked: the last
    checked first."""
    w = DriftWarning
    order = [w.ended_at.is_not(None), w.found_at.desc()] if status == "open" else [
        w.checked_at.desc()
    ]  # fmt: skip
    rows = await session.execute(
        select(w)
        .where(w.plant_id.in_(plant_ids), w.status == status)
        .order_by(*order, w.id)
        .limit(limit)
    )
    return list(rows.scalars())


async def open_count(session: AsyncSession, plant_ids: list[uuid.UUID]) -> int:
    rows = await session.execute(
        select(func.count())
        .select_from(DriftWarning)
        .where(DriftWarning.plant_id.in_(plant_ids), DriftWarning.status == "open")
    )
    return int(rows.scalar_one())


async def warning(
    session: AsyncSession, plant_ids: list[uuid.UUID], warning_id: uuid.UUID, *, lock: bool = False
) -> DriftWarning | None:
    q = select(DriftWarning).where(
        DriftWarning.id == warning_id, DriftWarning.plant_id.in_(plant_ids)
    )
    rows = await session.execute(q.with_for_update() if lock else q)
    return rows.scalar_one_or_none()


async def raised_as(session: AsyncSession, ncr_id: uuid.UUID) -> DriftWarning | None:
    """The warning that was checked off by raising this NCR (newest, if several)."""
    q = (
        select(DriftWarning)
        .where(DriftWarning.ncr_id == ncr_id)
        .order_by(DriftWarning.started_at.desc())
        .limit(1)
    )
    return (await session.execute(q)).scalar_one_or_none()
