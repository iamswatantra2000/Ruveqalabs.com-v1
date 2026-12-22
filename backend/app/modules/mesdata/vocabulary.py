"""SQL for the names and limits a plant's own data uses (ADR-015). Tenant-scoped, like trace.py."""

import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


@asynccontextmanager
async def bulk_read(session: AsyncSession) -> AsyncIterator[None]:
    """For queries that read a plant's whole history and join it to itself. Just after a file is
    loaded Postgres has no row counts yet, guesses a handful and picks nested loops, which then
    run for minutes. Hash joins and sorts in memory are quick with or without the counts.
    Ends with the block; on an error the transaction ends anyway."""
    await session.execute(text("SET LOCAL enable_nestloop = off"))
    await session.execute(text("SET LOCAL work_mem = '64MB'"))
    yield
    await session.execute(text("SET LOCAL enable_nestloop TO DEFAULT"))
    await session.execute(text("SET LOCAL work_mem TO DEFAULT"))


def KEY(col: str) -> str:  # noqa: N802 - reads as a constant in the SQL below
    """Same rule as service.limit_key."""
    return f"lower(btrim(regexp_replace({col}, '[_[:space:]]+', ' ', 'g')))"


CURRENT = """(p.unit_kind = 'serial' OR NOT EXISTS (
    SELECT 1 FROM production_events n
    WHERE n.tenant_id = p.tenant_id AND n.plant_id = p.plant_id AND n.unit_kind = 'lot'
      AND n.serial_no = p.serial_no AND n.import_job_id <> p.import_job_id AND n.id > p.id))"""
"""For `production_events p`: if two exports hold the same lot, only the newest loaded counts
(ADR-014 rule 3). Rows of one load have neighbouring ids, so a higher id elsewhere is newer."""


async def has_data(session: AsyncSession, plant_id: uuid.UUID) -> bool:
    row = await session.execute(
        text("""
            SELECT EXISTS (SELECT 1 FROM production_events WHERE plant_id = :plant)
                OR EXISTS (SELECT 1 FROM equipment_events WHERE plant_id = :plant)
                OR EXISTS (SELECT 1 FROM quality_results WHERE plant_id = :plant)
                OR EXISTS (SELECT 1 FROM material_consumption WHERE plant_id = :plant)
                OR EXISTS (SELECT 1 FROM plant_changes
                           WHERE plant_id = :plant AND withdrawn_at IS NULL)
        """),
        {"plant": plant_id},
    )
    return bool(row.scalar_one())


async def locations(session: AsyncSession, plant_id: uuid.UUID) -> list[tuple[str, int]]:
    rows = await session.execute(
        text(f"""
            SELECT p.location,
                   count(DISTINCT p.serial_no) FILTER (WHERE p.unit_kind = 'serial')
                   + coalesce(sum(p.qty) FILTER (WHERE p.unit_kind = 'lot'), 0)
            FROM production_events p
            WHERE p.plant_id = :plant AND p.event_type = 'completed' AND p.location IS NOT NULL
              AND {CURRENT}
            GROUP BY 1 ORDER BY 2 DESC, 1
        """),  # noqa: S608 - constant SQL, values bound
        {"plant": plant_id},
    )
    return [(r[0], int(r[1])) for r in rows]


async def defect_codes(session: AsyncSession, plant_id: uuid.UUID) -> list[tuple[str, int]]:
    rows = await session.execute(
        text("""
            SELECT defect_code, count(DISTINCT serial_no) FROM quality_results
            WHERE plant_id = :plant AND defect_code IS NOT NULL
            GROUP BY 1 ORDER BY 2 DESC, 1
        """),
        {"plant": plant_id},
    )
    return [(r[0], int(r[1])) for r in rows]


async def serials_like(session: AsyncSession, plant_id: uuid.UUID, pattern: str) -> tuple[int, int]:
    row = await session.execute(
        text("""
            SELECT count(DISTINCT serial_no) FILTER (WHERE serial_no ~ :pattern),
                   count(DISTINCT serial_no)
            FROM production_events
            WHERE plant_id = :plant AND event_type = 'completed' AND unit_kind = 'serial'
        """),
        {"plant": plant_id, "pattern": pattern},
    )
    fits, total = row.one()
    return int(fits), int(total)


async def part_nos(session: AsyncSession, plant_id: uuid.UUID) -> list[str]:
    rows = await session.execute(
        text("""
            SELECT DISTINCT part_no FROM production_events
            WHERE plant_id = :plant AND event_type = 'completed' AND part_no IS NOT NULL
            ORDER BY 1 LIMIT 1000
        """),
        {"plant": plant_id},
    )
    return list(rows.scalars())


async def measured(session: AsyncSession, plant_id: uuid.UUID) -> list[tuple[str, str, str | None]]:
    rows = await session.execute(
        text("""
            SELECT DISTINCT station, parameter, unit FROM process_parameters
            WHERE plant_id = :plant ORDER BY 1, 2
        """),
        {"plant": plant_id},
    )
    return [(r[0], r[1], r[2]) for r in rows]


async def staff_ids(session: AsyncSession, plant_id: uuid.UUID) -> list[str]:
    rows = await session.execute(
        text("""
            SELECT operator_id FROM production_events WHERE plant_id = :plant
            UNION SELECT operator_id FROM equipment_events WHERE plant_id = :plant
            UNION SELECT inspector_id FROM quality_results WHERE plant_id = :plant
        """),
        {"plant": plant_id},
    )
    return [x for x in rows.scalars() if x and x.strip()]


LIMITED = f"""
    lim AS (
        SELECT {KEY("part_no")} AS part, {KEY("station")} AS station,
               {KEY("parameter")} AS parameter, {KEY("coalesce(unit, '')")} AS unit, low, high
        FROM unnest(CAST(:l_part_no AS text[]), CAST(:l_station AS text[]),
                    CAST(:l_parameter AS text[]), CAST(:l_unit AS text[]),
                    CAST(:l_low AS float8[]), CAST(:l_high AS float8[]))
             AS l (part_no, station, parameter, unit, low, high)
    ),
    part AS (
        SELECT DISTINCT ON (serial_no) serial_no, {KEY("part_no")} AS part
        FROM production_events JOIN serials USING (serial_no)
        WHERE plant_id = :plant AND part_no IS NOT NULL
        ORDER BY serial_no, (event_type = 'completed') DESC, ts DESC
    ),
    measured AS MATERIALIZED (
        SELECT pp.id, pp.serial_no, pp.station, pp.equipment_id, pp.parameter, pp.value, pp.unit,
               pp.ts, pp.source_row, pp.import_job_id, lim.low AS lsl, lim.high AS usl
        FROM process_parameters pp
        JOIN serials USING (serial_no)
        LEFT JOIN part USING (serial_no)
        LEFT JOIN lim ON lim.part = part.part
            AND lim.station = {KEY("pp.station")}
            AND lim.parameter = {KEY("pp.parameter")}
            AND lim.unit = {KEY("coalesce(pp.unit, '')")}
        WHERE pp.plant_id = :plant
    )
"""  # noqa: S608 - only constants are put in
"""CTEs after a `serials` CTE: each measured value with the plant's limits for that part, station
and measurement. A limit counts only in its own unit: 195 kN must never judge a value in newtons.
Limits are joined when reading: plant records are never edited (migration 0005)."""


def limit_params(limits: list[dict[str, Any]]) -> dict[str, Any]:
    cols = ("part_no", "station", "parameter", "unit", "low", "high")
    return {f"l_{c}": [x[c] for x in limits] for c in cols}
