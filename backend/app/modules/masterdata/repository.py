"""SQL for the masterdata module's own tables (tenant-scoped; callers pass a tenant transaction)."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.masterdata.models import DefectCode, ProcessLimit, StockLocation


async def defects(session: AsyncSession, plant_ids: list[uuid.UUID]) -> list[DefectCode]:
    rows = await session.execute(
        select(DefectCode).where(DefectCode.plant_id.in_(plant_ids)).order_by(DefectCode.code)
    )
    return list(rows.scalars())


async def limits(session: AsyncSession, plant_id: uuid.UUID) -> list[ProcessLimit]:
    p = ProcessLimit
    rows = await session.execute(
        select(p).where(p.plant_id == plant_id).order_by(p.part_no, p.station, p.parameter)
    )
    return list(rows.scalars())


async def locations(session: AsyncSession, plant_id: uuid.UUID) -> list[StockLocation]:
    rows = await session.execute(
        select(StockLocation).where(StockLocation.plant_id == plant_id).order_by(StockLocation.name)
    )
    return list(rows.scalars())
