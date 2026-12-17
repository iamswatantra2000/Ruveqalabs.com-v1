"""Public interface of the mesdata module; the only thing other modules may import.

Plant records are written only by ingestion (load, rollback), and typed changes only by the ncr
module, always inside the caller's tenant transaction.
"""

import uuid
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.mesdata import repository, trace
from app.modules.mesdata.models import PlantChange

# Column order per table for load_rows. tenant_id, plant_id and import_job_id come first and
# are filled in here, so callers can't tag rows with someone else's tenant or job.
COMMON = ("tenant_id", "plant_id", "import_job_id")
COLUMNS: dict[str, tuple[str, ...]] = {
    "production_events": (
        "source_row", "line", "station", "serial_no", "event_type", "ts", "part_no", "part_rev",
        "work_order", "result", "tool_id", "operator_id", "ref", "location",
    ),
    "process_parameters": (
        "source_row", "line", "station", "serial_no", "ts", "parameter", "value", "unit", "lsl",
        "usl",
    ),
    "material_consumption": (
        "source_row", "line", "serial_no", "material_type", "lot_no", "supplier_code", "qty",
        "uom", "ts",
    ),
    "quality_results": (
        "source_row", "line", "station", "serial_no", "check_code", "result", "defect_code",
        "raw_value", "inspector_id", "ts", "remarks",
    ),
    "equipment_events": (
        "source_row", "line", "station", "event_type", "ts_start", "ts_end", "equipment_id",
        "code", "text", "tool_out", "tool_in", "operator_id", "counter", "ref",
    ),
}  # fmt: skip
TABLES = tuple(COLUMNS)


@dataclass(frozen=True, slots=True)
class PlantCoverage:
    plant_id: uuid.UUID
    parts: int
    first_at: datetime | None
    last_at: datetime | None
    stations: list[str]


async def load_rows(
    session: AsyncSession,
    *,
    tenant_id: uuid.UUID,
    plant_id: uuid.UUID,
    import_job_id: uuid.UUID,
    records: Mapping[str, Iterable[Mapping[str, Any]]],
) -> dict[str, int]:
    """Append records (dicts keyed by COLUMNS[table]) to each MES table. Returns rows per table."""
    counts: dict[str, int] = {}
    head = (tenant_id, plant_id, import_job_id)
    for table, rows in records.items():
        cols = COLUMNS[table]
        counts[table] = await repository.copy_rows(
            session, table, COMMON + cols, (head + tuple(r[c] for c in cols) for r in rows)
        )
    await repository.analyze(session)  # the planner must see the new rows before any trace
    return counts


async def delete_job(session: AsyncSession, import_job_id: uuid.UUID) -> dict[str, int]:
    """Remove every row one import loaded (rollback). Other jobs are untouched."""
    return await repository.delete_job(session, import_job_id)


async def coverage(session: AsyncSession, plant_ids: list[uuid.UUID]) -> list[PlantCoverage]:
    stations = await repository.stations(session, plant_ids)
    rows = {r[0]: r for r in await repository.coverage(session, plant_ids)}
    return [
        PlantCoverage(
            p,
            int(rows[p][1]) if p in rows else 0,
            rows[p][2] if p in rows else None,
            rows[p][3] if p in rows else None,
            stations.get(p, []),
        )
        for p in plant_ids
    ]


async def table_counts(session: AsyncSession, plant_ids: list[uuid.UUID]) -> dict[str, int]:
    return await repository.table_counts(session, plant_ids)


# ---- Trace reads (Slice 2) -----------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SerialFound:
    serial_no: str
    line: str
    part_no: str | None
    completed_at: datetime


@dataclass(frozen=True, slots=True)
class Run:
    """An unbroken stretch of parts: between two tool changes at one station (kind "tool",
    key = station, value = tool), one material lot (kind "lot", key = material type), or the
    parts between two times a person set (kind "manual")."""

    kind: str
    key: str
    value: str
    parts: int
    from_ts: datetime
    to_ts: datetime
    first_serial: str
    last_serial: str


@dataclass(frozen=True, slots=True)
class ToolChange:
    station: str
    at: datetime
    tool_out: str | None
    tool_in: str | None
    operator_id: str | None
    source_row: int


async def find_serials(
    session: AsyncSession, plant_id: uuid.UUID, serials: list[str]
) -> list[SerialFound]:
    return [SerialFound(*r) for r in await trace.serial_check(session, plant_id, serials)]


@dataclass(frozen=True, slots=True)
class Reject:
    serial_no: str
    line: str
    station: str
    at: datetime
    raw_value: str | None


async def rejects(
    session: AsyncSession,
    plant_id: uuid.UUID,
    defect_code: str,
    *,
    import_job_id: uuid.UUID | None = None,
    limit: int = 500,
) -> tuple[uuid.UUID | None, int, list[Reject]]:
    """Parts the plant itself rejected for `defect_code`, from one import (default the newest)."""
    job, total, rows = await trace.rejects(session, plant_id, defect_code, import_job_id, limit)
    return (
        job,
        total,
        [Reject(r["serial_no"], r["line"], r["station"], r["ts"], r["raw_value"]) for r in rows],
    )


async def runs_containing(
    session: AsyncSession, plant_id: uuid.UUID, line: str, serials: list[str]
) -> list[Run]:
    """Every tool run and lot run that holds all `serials`, shortest first (tool before lot)."""
    tools = [Run("tool", **r) for r in await trace.tool_runs(session, plant_id, line, serials)]
    lots = [Run("lot", **r) for r in await trace.lot_runs(session, plant_id, line, serials)]
    return sorted(tools + lots, key=lambda r: (r.parts, r.kind != "tool", r.key))


async def completed_run(
    session: AsyncSession, plant_id: uuid.UUID, line: str, from_ts: datetime, to_ts: datetime
) -> Run | None:
    """Every part that finished `line` between two times (kind "manual": a person set them)."""
    row = await trace.completed_run(session, plant_id, line, from_ts, to_ts)
    return Run("manual", "range", "", **row) if row else None


async def tool_changes(session: AsyncSession, plant_id: uuid.UUID, line: str) -> list[ToolChange]:
    return [ToolChange(**r) for r in await trace.tool_changes(session, plant_id, line)]


async def range_profile(
    session: AsyncSession, plant_id: uuid.UUID, line: str, run: Run, defect_code: str | None
) -> dict[str, Any]:
    """parts, out_of_limit, caught_in_house, limits [{station, parameter, unit, side, lim,
    parts}], locations {location: parts} for the parts in `run`."""
    return await trace.range_profile(
        session,
        plant_id,
        line,
        kind=run.kind,
        key=run.key,
        value=run.value,
        from_ts=run.from_ts,
        to_ts=run.to_ts,
        defect_code=defect_code,
    )


async def window(
    session: AsyncSession, plant_id: uuid.UUID, line: str, from_ts: datetime, to_ts: datetime
) -> dict[str, list[dict[str, Any]]]:
    """Parts completed on `line` in [from_ts, to_ts] with their passes, parameters, lots,
    inspections, and the line's equipment events (see trace.window)."""
    return await trace.window(session, plant_id, line, from_ts, to_ts)


# ---- What changed (ADR-014) ----------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ChangeInfo:
    id: uuid.UUID
    kind: str
    started_at: datetime
    before: str | None
    after: str | None
    equipment_id: str | None
    reference: str | None
    entered_by: uuid.UUID | None


def _change(c: PlantChange) -> ChangeInfo:
    return ChangeInfo(
        c.id, c.kind, c.started_at, c.before, c.after, c.equipment_id, c.reference, c.entered_by
    )


async def enter_change(
    session: AsyncSession,
    *,
    tenant_id: uuid.UUID,
    plant_id: uuid.UUID,
    ncr_id: uuid.UUID,
    entered_by: uuid.UUID,
    kind: str,
    started_at: datetime,
    before: str | None,
    after: str,
    equipment_id: str | None,
    reference: str | None,
) -> ChangeInfo:
    """A change a person typed on an NCR. It is never plant data: it has no import or row."""
    row = PlantChange(
        tenant_id=tenant_id,
        plant_id=plant_id,
        ncr_id=ncr_id,
        entered_by=entered_by,
        kind=kind,
        started_at=started_at,
        before=before,
        after=after,
        equipment_id=equipment_id,
        reference=reference,
    )
    return _change(await repository.add_change(session, row))


async def entered_changes(session: AsyncSession, ncr_id: uuid.UUID) -> list[ChangeInfo]:
    return [_change(c) for c in await repository.ncr_changes(session, ncr_id)]


async def withdraw_change(
    session: AsyncSession, ncr_id: uuid.UUID, change_id: uuid.UUID, *, by: uuid.UUID
) -> bool:
    """Take back a typed change; the row stays. False if it isn't a standing change of this NCR."""
    for c in await repository.ncr_changes(session, ncr_id):
        if c.id == change_id:
            c.withdrawn_at, c.withdrawn_by = datetime.now(UTC), by
            return True
    return False
