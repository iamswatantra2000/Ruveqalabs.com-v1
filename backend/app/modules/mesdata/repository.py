"""SQL for the mesdata module's own tables (tenant-scoped; callers pass a tenant transaction)."""

import uuid
from collections.abc import Iterable, Sequence
from datetime import datetime
from typing import Any

from psycopg import AsyncConnection, sql
from sqlalchemy import delete, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.mesdata.models import (
    EquipmentEvent,
    MaterialConsumption,
    PlantChange,
    ProcessParameter,
    ProductionEvent,
    QualityResult,
)
from app.modules.mesdata.vocabulary import CURRENT

MesModel = (
    type[ProductionEvent]
    | type[ProcessParameter]
    | type[MaterialConsumption]
    | type[QualityResult]
    | type[EquipmentEvent]
)
MODELS: dict[str, MesModel] = {
    "production_events": ProductionEvent,
    "process_parameters": ProcessParameter,
    "material_consumption": MaterialConsumption,
    "quality_results": QualityResult,
    "equipment_events": EquipmentEvent,
}


async def copy_rows(
    session: AsyncSession, table: str, columns: Sequence[str], rows: Iterable[Sequence[Any]]
) -> int:
    """Bulk-append rows to `table` inside the caller's tenant transaction.

    Postgres refuses COPY into a table with row-level security, so rows are COPYed into a
    temporary staging table (no RLS, private to this transaction, dropped at commit) and then
    moved with INSERT ... SELECT, which goes through the RLS WITH CHECK like any insert: a row
    tagged with another tenant or plant fails the whole load.
    """
    if table not in MODELS:
        raise ValueError(f"unknown MES table {table}")
    conn = await session.connection()
    raw = await conn.get_raw_connection()
    pg: AsyncConnection[Any] = raw.driver_connection  # type: ignore[assignment]
    target, stage = sql.Identifier(table), sql.Identifier(f"stage_{table}")
    cols = sql.SQL(", ").join(map(sql.Identifier, columns))
    async with pg.cursor() as cur:
        await cur.execute(
            sql.SQL("CREATE TEMP TABLE {} ON COMMIT DROP AS SELECT {} FROM {} WITH NO DATA").format(
                stage, cols, target
            )
        )
        async with cur.copy(sql.SQL("COPY {} ({}) FROM STDIN").format(stage, cols)) as copy:
            for row in rows:
                await copy.write_row(row)
        await cur.execute(
            sql.SQL("INSERT INTO {} ({}) SELECT {} FROM {}").format(target, cols, cols, stage)
        )
        return int(cur.rowcount)


async def delete_job(session: AsyncSession, import_job_id: uuid.UUID) -> dict[str, int]:
    counts: dict[str, int] = {}
    for table, model in MODELS.items():
        result = await session.execute(delete(model).where(model.import_job_id == import_job_id))
        counts[table] = int(result.rowcount or 0)  # type: ignore[attr-defined]
    return counts


async def coverage(
    session: AsyncSession, plant_ids: list[uuid.UUID]
) -> list[tuple[uuid.UUID, int, datetime | None, datetime | None, int]]:
    """Per plant: finished parts (pieces for lots), the first / last completion time, and lots."""
    result = await session.execute(
        text(f"""
            SELECT p.plant_id, sum(p.qty), min(p.ts), max(p.ts),
                   count(DISTINCT p.serial_no) FILTER (WHERE p.unit_kind = 'lot')
            FROM production_events p
            WHERE p.plant_id = ANY(:plants) AND p.event_type = 'completed' AND {CURRENT}
            GROUP BY p.plant_id
        """),  # noqa: S608 - constant SQL, values bound
        {"plants": plant_ids},
    )
    return [(r[0], int(r[1]), r[2], r[3], int(r[4])) for r in result.all()]


async def stations(session: AsyncSession, plant_ids: list[uuid.UUID]) -> dict[uuid.UUID, list[str]]:
    pp = ProcessParameter
    result = await session.execute(
        select(pp.plant_id, pp.station).where(pp.plant_id.in_(plant_ids)).distinct()
    )
    out: dict[uuid.UUID, list[str]] = {}
    for plant_id, station in result.all():
        out.setdefault(plant_id, []).append(station)
    return {k: sorted(v) for k, v in out.items()}


async def table_counts(session: AsyncSession, plant_ids: list[uuid.UUID]) -> dict[str, int]:
    counts = {}
    for table, model in MODELS.items():
        result = await session.execute(
            select(func.count()).select_from(model).where(model.plant_id.in_(plant_ids))
        )
        counts[table] = int(result.scalar_one())
    return counts


async def analyze(session: AsyncSession) -> None:
    """Refresh planner statistics on the MES tables (owner-defined mes_analyze(), migration
    0007). Without it the first trace after a fresh load can take minutes."""
    await session.execute(text("SELECT mes_analyze()"))


async def add_change(session: AsyncSession, change: PlantChange) -> PlantChange:
    session.add(change)
    await session.flush()
    await session.refresh(change)
    return change


async def ncr_changes(session: AsyncSession, ncr_id: uuid.UUID) -> list[PlantChange]:
    """The changes typed on one NCR that still stand, in the order they were typed."""
    rows = await session.execute(
        select(PlantChange)
        .where(PlantChange.ncr_id == ncr_id, PlantChange.withdrawn_at.is_(None))
        .order_by(PlantChange.created_at, PlantChange.id)
    )
    return list(rows.scalars())
