"""Public interface of the mesdata module; the only thing other modules may import.

Plant records are written only by ingestion (load, rollback), and typed changes only by the ncr
module, always inside the caller's tenant transaction.
"""

import uuid
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.mesdata import lookups, repository, series, trace, vocabulary
from app.modules.mesdata import rejects as rejected_sql
from app.modules.mesdata.models import PlantChange
from app.modules.mesdata.vocabulary import bulk_read

# Column order per table for load_rows. tenant_id, plant_id and import_job_id come first and
# are filled in here, so callers can't tag rows with someone else's tenant or job.
COMMON = ("tenant_id", "plant_id", "import_job_id")
COLUMNS: dict[str, tuple[str, ...]] = {
    "production_events": (
        "source_row", "line", "station", "serial_no", "event_type", "ts", "part_no", "part_rev",
        "work_order", "result", "tool_id", "operator_id", "ref", "location", "unit_kind", "qty",
        "ts_start", "equipment_id",
    ),
    "process_parameters": (
        "source_row", "line", "station", "serial_no", "ts", "parameter", "value", "unit", "lsl",
        "usl", "equipment_id",
    ),
    "material_consumption": (
        "source_row", "line", "serial_no", "material_type", "lot_no", "supplier_code", "qty",
        "uom", "ts",
    ),
    "quality_results": (
        "source_row", "line", "station", "serial_no", "check_code", "result", "defect_code",
        "raw_value", "inspector_id", "ts", "remarks", "equipment_id", "qty_checked", "qty_failed",
    ),
    "equipment_events": (
        "source_row", "line", "station", "event_type", "ts_start", "ts_end", "equipment_id",
        "code", "text", "tool_out", "tool_in", "operator_id", "counter", "ref",
    ),
}  # fmt: skip
TABLES = tuple(COLUMNS)
# What a record means when it leaves these out: one part, on a machine nobody named.
DEFAULTS: dict[str, Any] = {
    "unit_kind": "serial", "qty": 1, "ts_start": None, "equipment_id": None,
    "qty_checked": None, "qty_failed": None,
}  # fmt: skip


NO_LINE = "Not given"  # stored when a plant's file has no line column; tracing needs a value


def named_line(line: str | None) -> str | None:
    """The line as people should read it: None when the plant never named one."""
    return None if line == NO_LINE else line


@dataclass(frozen=True, slots=True)
class PlantCoverage:
    plant_id: uuid.UUID
    parts: int  # pieces, when the plant tracks lots
    first_at: datetime | None
    last_at: datetime | None
    stations: list[str]
    lots: int = 0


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
            session,
            table,
            COMMON + cols,
            (head + tuple(r[c] if c in r else DEFAULTS[c] for c in cols) for r in rows),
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
            int(rows[p][4]) if p in rows else 0,
        )
        for p in plant_ids
    ]


async def table_counts(session: AsyncSession, plant_ids: list[uuid.UUID]) -> dict[str, int]:
    return await repository.table_counts(session, plant_ids)


# ---- Trace reads (Slice 2) -----------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SerialFound:
    """A serial or lot the plant finished. A lot ran from `started_at` to `completed_at`."""

    serial_no: str
    line: str
    part_no: str | None
    completed_at: datetime
    started_at: datetime
    unit_kind: str


@dataclass(frozen=True, slots=True)
class Run:
    """An unbroken stretch of parts: between two tool changes on one machine (kind "tool",
    key = machine, or the station when no machine is named, value = tool), one material lot
    (kind "lot", key = material type), or the parts between two times a person set ("manual").
    `missing`: the asked parts it does not hold."""

    kind: str
    key: str
    value: str
    parts: int
    from_ts: datetime
    to_ts: datetime
    first_serial: str
    last_serial: str
    station: str | None = None
    missing: list[str] = field(default_factory=list)
    made_from: datetime | None = None  # lots: when the first one began; from_ts is when it ended


@dataclass(frozen=True, slots=True)
class ToolChange:
    station: str
    at: datetime
    tool_out: str | None
    tool_in: str | None
    operator_id: str | None
    source_row: int
    equipment_id: str | None = None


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
    defect_codes: list[str],
    *,
    import_job_id: uuid.UUID | None = None,
    limit: int = 500,
) -> tuple[uuid.UUID | None, int, list[Reject]]:
    """Parts the plant itself rejected for a defect (`defect_codes`: every way the files write
    it), from one import (default the newest)."""
    job, total, rows = await trace.rejects(session, plant_id, defect_codes, import_job_id, limit)
    return (
        job,
        total,
        [Reject(r["serial_no"], r["line"], r["station"], r["ts"], r["raw_value"]) for r in rows],
    )


async def runs_containing(
    session: AsyncSession, plant_id: uuid.UUID, line: str, serials: list[str]
) -> list[Run]:
    """Every tool run and lot run that holds all `serials`, shortest first (tool before lot).
    When none does, the ones that hold most of them, fullest first, with what they miss."""
    async with bulk_read(session):
        by_tool = await trace.tool_runs(session, plant_id, line, serials)
        by_lot = await trace.lot_runs(session, plant_id, line, serials)
    tools = [Run("tool", **r) for r in by_tool]
    if any(r.value is None for r in tools):
        tools = _named(tools, await tool_changes(session, plant_id, line))
    lots = [Run("lot", **r) for r in by_lot]
    runs = tools + lots
    runs = [r for r in runs if not r.missing] or runs
    if await trace.any_lots(session, plant_id, serials):
        counted = []
        for r in runs:
            n, began = await trace.pieces(
                session, plant_id, line, r.kind, r.key, r.value, r.from_ts, r.to_ts
            )
            counted.append(replace(r, parts=n, made_from=began))
        runs = counted
    return sorted(runs, key=lambda r: (len(r.missing), r.parts, r.kind != "tool", r.key, r.value))


async def completed_run(
    session: AsyncSession, plant_id: uuid.UUID, line: str, from_ts: datetime, to_ts: datetime
) -> Run | None:
    """Every part that finished `line` between two times (kind "manual": a person set them)."""
    row = await trace.completed_run(session, plant_id, line, from_ts, to_ts)
    return Run("manual", "range", "", **row) if row else None


def _named(runs: list[Run], changes: "list[ToolChange]") -> list[Run]:
    """A plant whose part records name no tool: the tool is the one the change before the run
    put in, from the tool-change file (the same machine rule as trace.tool_runs)."""
    out = []
    for r in runs:
        if r.value is None:
            ours = [
                c
                for c in changes
                if c.at <= r.from_ts
                and (
                    c.equipment_id == r.key
                    if c.equipment_id and r.key != r.station
                    else c.station == r.station
                )
            ]
            r = replace(r, value=(ours[-1].tool_in if ours else None) or "not named")
        out.append(r)
    return out


async def tool_changes(session: AsyncSession, plant_id: uuid.UUID, line: str) -> list[ToolChange]:
    return [ToolChange(**r) for r in await trace.tool_changes(session, plant_id, line)]


@dataclass(frozen=True, slots=True)
class LimitFor:
    """One of the plant's limits (masterdata); passed in, as the settings belong to it."""

    part_no: str
    station: str
    parameter: str
    unit: str | None
    low: float | None
    high: float | None


async def range_profile(
    session: AsyncSession,
    plant_id: uuid.UUID,
    line: str,
    run: Run,
    *,
    defect_codes: list[str] | None,
    limits: list[LimitFor],
) -> dict[str, Any]:
    """parts, made_from (lots: when the first one began), out_of_limit, caught_in_house,
    limits_set, limits [{station, parameter, unit, side, lim, parts}], locations
    {location: parts}, units [{number, location, pieces}] (lots only) for the parts in `run`.
    Lots count as pieces, but `out_of_limit` counts lots."""
    async with bulk_read(session):
        found = await trace.range_profile(
            session,
            plant_id,
            line,
            kind=run.kind,
            key=run.key,
            value=run.value,
            from_ts=run.from_ts,
            to_ts=run.to_ts,
            defect_codes=defect_codes,
            limits=[asdict(x) for x in limits],
        )
    return found


async def window(
    session: AsyncSession,
    plant_id: uuid.UUID,
    line: str,
    from_ts: datetime,
    to_ts: datetime,
    limits: list[LimitFor],
) -> dict[str, list[dict[str, Any]]]:
    """Parts completed on `line` in [from_ts, to_ts] with their passes, parameters, lots,
    inspections, and the line's equipment events (see trace.window)."""
    async with bulk_read(session):
        rows = await trace.window(
            session, plant_id, line, from_ts, to_ts, [asdict(x) for x in limits]
        )
    return rows


async def lot_pieces(session: AsyncSession, plant_id: uuid.UUID, lots: list[str]) -> dict[str, int]:
    """Pieces of each of these lots in the plant data now (the newest export of a lot counts)."""
    return await trace.lot_pieces(session, plant_id, lots)


# ---- Supplier quality (docs/plans/supplier-quality.md) ----------------------------------------


@dataclass(frozen=True, slots=True)
class SupplierHint:
    """A supplier whose lots are in an NCR's parts: a suggestion, never the cause."""

    supplier: str
    lots: list[str]
    parts: int  # how many of the NCR's serials or lots hold its material


@dataclass(frozen=True, slots=True)
class SupplierUse:
    supplier: str
    lots: int
    parts_built: int  # pieces built with its lots, each part once


async def suppliers_in(
    session: AsyncSession, plant_id: uuid.UUID, serials: list[str]
) -> list[SupplierHint]:
    if not serials:
        return []
    return [SupplierHint(*r) for r in await trace.suppliers_in(session, plant_id, serials)]


async def supplier_use(
    session: AsyncSession, plant_id: uuid.UUID, since: datetime | None
) -> list[SupplierUse]:
    return [SupplierUse(*r) for r in await trace.supplier_use(session, plant_id, since)]


# ---- Traceability Q&A (ADR-016) -------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Examples:
    """The newest of each thing a person can ask about. None: the plant has no such records."""

    lot: str | None
    unit: str | None
    unit_is_lot: bool
    tool: str | None
    station: str | None
    station_is_machine: bool
    failed_at: datetime | None
    checked: bool
    note: str | None


async def examples(session: AsyncSession, plant_id: uuid.UUID) -> Examples:
    return Examples(**await lookups.examples(session, plant_id))


@dataclass(frozen=True, slots=True)
class Asked:
    """Which parts and lots a question is about. `kind`: "lot" (made with this material lot),
    "tool" (ran on this tool, in [start, end)) or "note" (on this dispatch note)."""

    kind: str
    value: str
    start: datetime | None = None
    end: datetime | None = None

    def params(self) -> tuple[str, dict[str, Any]]:
        value = self.value.strip().upper()
        return self.kind, {"value": value, "start": self.start, "end": self.end}


@dataclass(frozen=True, slots=True)
class PlaceCount:
    location: str | None  # None: no file says where these are
    pieces: int
    units: int  # parts, or lots
    notes: int  # dispatch notes they left on


@dataclass(frozen=True, slots=True)
class UnitsFound:
    """The parts and lots asked about. `pieces` counts parts, and whole lots."""

    units: int
    pieces: int
    has_lots: bool
    note_at: list[datetime] | None  # the dates on their dispatch notes
    shared: list[str]  # lots that were running when the tool was changed
    places: list[PlaceCount]


@dataclass(frozen=True, slots=True)
class MadeRow:
    """One part or lot in one place, and the plant row that says so (None: never finished).
    `used_at`: when the material went in, when it ran on the tool; `note_at`: the date on the note.
    `proof_job` and `proof_rows`: the pass on the tool, when that was the question."""

    serial_no: str
    used_at: datetime
    stations: str | None
    proof_job: uuid.UUID | None
    proof_rows: list[int] | None
    unit_kind: str
    part_no: str | None
    location: str | None
    pieces: int
    ts: datetime | None
    source_row: int | None
    import_job_id: uuid.UUID | None
    note: str | None
    note_at: datetime | None


async def as_written(
    session: AsyncSession, plant_id: uuid.UUID, kind: str, value: str
) -> str | None:
    """The plant's own spelling of a lot, unit, tool, station or note; None if it has none."""
    return await lookups.as_written(session, plant_id, kind, value.strip().upper())


async def as_typed(session: AsyncSession, plant_id: uuid.UUID, kind: str, value: str) -> str | None:
    """Like `as_written`, and then also "t42" for T-42 and "47815" for BRK220-L3-0047815, when
    only one number fits."""
    if exact := await as_written(session, plant_id, kind, value):
        return exact
    digits = value.strip()
    if len(digits) > 1 and digits.isascii() and digits.isdigit():
        return await lookups.same_ending(session, plant_id, kind, digits)
    if kind == "unit":
        return None
    return await lookups.same_letters(session, plant_id, kind, value)


async def containing(
    session: AsyncSession, plant_id: uuid.UUID, typed: str, limit: int
) -> list[tuple[str, str]]:
    """The plant's numbers that hold what was typed so far, as (kind, number). Needs two
    characters and a digit: anything less fits too many to help."""
    bare = "".join(c for c in typed.upper() if c.isalnum())
    if len(bare) < 2 or not any(c.isdigit() for c in bare):
        return []
    return await lookups.containing(session, plant_id, bare, limit)


async def place_of_tool(session: AsyncSession, plant_id: uuid.UUID, tool: str) -> str | None:
    """The one station or machine where this tool was changed; None if none or several."""
    places = await lookups.places_of(session, plant_id, tool)
    return places[0] if len(places) == 1 else None


async def units_found(
    session: AsyncSession, plant_id: uuid.UUID, asked: Asked
) -> UnitsFound | None:
    found = await lookups.units_found(session, plant_id, *asked.params())
    if found is None:
        return None
    places = [PlaceCount(**p) for p in found.pop("places")]
    return UnitsFound(**found, places=places)


async def unit_records(
    session: AsyncSession,
    plant_id: uuid.UUID,
    asked: Asked,
    *,
    limit: int,
    offset: int,
    place: str | None = None,
) -> list[MadeRow]:
    """`limit` and `offset` count parts or lots; a lot in two places gives two rows."""
    kind, params = asked.params()
    return [
        MadeRow(**r)
        for r in await lookups.unit_records(session, plant_id, kind, params, limit, offset, place)
    ]


@dataclass(frozen=True, slots=True)
class Step:
    """One pass of a part or lot through a station, with what was measured there."""

    station: str
    equipment_id: str | None
    tools: list[str]
    values: list[dict[str, Any]]  # parameter, value, unit, lsl, usl
    at: datetime
    import_job_id: uuid.UUID
    rows: list[int]
    measured_only: bool  # the plant's files hold no pass, only the value


@dataclass(frozen=True, slots=True)
class MaterialIn:
    material_type: str
    lot_no: str
    at: datetime
    import_job_id: uuid.UUID
    rows: list[int]


@dataclass(frozen=True, slots=True)
class Check:
    station: str
    result: str
    defect_code: str | None
    checked: int | None
    failed: int | None
    at: datetime
    import_job_id: uuid.UUID
    rows: list[int]


@dataclass(frozen=True, slots=True)
class History:
    """Everything the plant's files hold about one part or lot. `made` is empty until it is
    finished, and has a row per place for a lot."""

    made: list[MadeRow]
    made_from: datetime | None
    steps: list[Step]
    materials: list[MaterialIn]
    checks: list[Check]


def _newest(rows: list[dict[str, Any]], *key: str) -> list[list[dict[str, Any]]]:
    """Rows that state the same fact, from the newest file that states it: two exports of one week
    hold most facts twice. One group per fact, oldest first. Rows come oldest first."""
    groups: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    for r in rows:
        groups.setdefault(tuple(r[k] for k in key), []).append(r)
    out = []
    for group in groups.values():
        job = max(group, key=lambda r: r["id"])["import_job_id"]
        out.append([r for r in group if r["import_job_id"] == job])
    return out


def _rows(group: list[dict[str, Any]]) -> list[int]:
    return sorted({r["source_row"] for r in group})


def _unique(values: Iterable[Any]) -> list[Any]:
    return list(dict.fromkeys(v for v in values if v is not None))


async def history(
    session: AsyncSession, plant_id: uuid.UUID, number: str, limits: list[LimitFor]
) -> History:
    got = await lookups.history(session, plant_id, number, [asdict(x) for x in limits])
    where = ("station", "equipment_id", "ts")
    measured: dict[tuple[Any, ...], list[dict[str, Any]]] = {}
    for group in _newest(got["values"], *where, "parameter"):
        at = tuple(group[0][k] for k in where)
        seen = {(r["value"], r["unit"]): r for r in group}  # a lot repeats its value on each row
        measured.setdefault(at, []).extend(seen.values())
    steps = []
    for group in _newest(got["passes"], *where):
        first = group[0]
        values = measured.pop(tuple(first[k] for k in where), [])
        tools = _unique(r["tool_id"] for r in group)
        steps.append(
            Step(first["station"], first["equipment_id"], tools, values, first["ts"],
                 first["import_job_id"], _rows(group), False)
        )  # fmt: skip
    for values in measured.values():
        first = values[0]
        same_file = [r for r in values if r["import_job_id"] == first["import_job_id"]]
        steps.append(
            Step(first["station"], first["equipment_id"], [], values, first["ts"],
                 first["import_job_id"], _rows(same_file), True)
        )  # fmt: skip
    materials = [
        MaterialIn(g[0]["material_type"], g[0]["lot_no"], g[0]["ts"], g[0]["import_job_id"],
                   _rows(g))
        for g in _newest(got["materials"], "material_type", "lot_no")
    ]  # fmt: skip
    checks = [
        Check(r["station"], r["result"], r["defect_code"], r["qty_checked"], r["qty_failed"],
              r["ts"], r["import_job_id"], [r["source_row"]])
        for g in _newest(got["checks"], "station", "check_code", "ts", "defect_code", "result")
        for r in g
    ]  # fmt: skip
    return History(
        [MadeRow(**r) for r in got["made"]],
        got["made_from"],
        sorted(steps, key=lambda x: (x.at, x.station)),
        sorted(materials, key=lambda x: (x.at, x.material_type)),
        sorted(checks, key=lambda x: (x.at, x.station)),
    )


@dataclass(frozen=True, slots=True)
class ChangeRow:
    station: str
    equipment_id: str | None
    tool_out: str | None
    tool_in: str | None
    started_at: datetime
    ended_at: datetime | None
    import_job_id: uuid.UUID
    source_row: int


async def changes_at(session: AsyncSession, plant_id: uuid.UUID, place: str) -> list[ChangeRow]:
    """Every tool change at one station or machine, newest first. One loaded twice counts once."""
    rows = await lookups.changes_at(session, plant_id, place.strip().upper())
    out = [
        ChangeRow(r["station"], r["equipment_id"], r["tool_out"], r["tool_in"], r["ts_start"],
                  r["ts_end"], r["import_job_id"], r["source_row"])
        for group in _newest(rows, "station", "equipment_id", "ts_start")
        for r in group
    ]  # fmt: skip
    return sorted(out, key=lambda c: (c.ended_at or c.started_at, c.station), reverse=True)


@dataclass(frozen=True, slots=True)
class FailedCount:
    defect: str | None
    pieces: int


@dataclass(frozen=True, slots=True)
class FailuresFound:
    """Failed checks. `pieces` counts a part once, however often it failed, and the failed pieces
    of a lot. `uncounted`: lots that failed with no number of pieces."""

    checks: int
    units: int
    pieces: int
    has_lots: bool
    uncounted: int
    by_defect: list[FailedCount]


@dataclass(frozen=True, slots=True)
class FailedRow:
    serial_no: str
    station: str
    ts: datetime
    defect: str | None
    checked: int | None
    failed: int | None
    import_job_id: uuid.UUID
    rows: list[int]


@dataclass(frozen=True, slots=True)
class FailedIn:
    """Failures in [start, end), of one defect or any. `codes` maps the way the files write each
    defect to the plant's code for it; masterdata knows that, so it is passed in."""

    start: datetime | None
    end: datetime | None
    defect: str | None
    codes: dict[str, str]

    def params(self) -> dict[str, Any]:
        return {
            "start": self.start, "end": self.end, "defect": self.defect,
            "raw": list(self.codes), "code": list(self.codes.values()),
        }  # fmt: skip


async def failures(session: AsyncSession, plant_id: uuid.UUID, asked: FailedIn) -> FailuresFound:
    found = await lookups.failures(session, plant_id, asked.params())
    by = [FailedCount(**d) for d in found.pop("by_defect")]
    return FailuresFound(**found, by_defect=by)


async def failure_records(
    session: AsyncSession, plant_id: uuid.UUID, asked: FailedIn, *, limit: int, offset: int
) -> list[FailedRow]:
    rows = await lookups.failure_records(session, plant_id, asked.params(), limit, offset)
    return [FailedRow(**r) for r in rows]


async def last_check(session: AsyncSession, plant_id: uuid.UUID) -> datetime | None:
    """When the newest inspection result is from. None: the plant has none."""
    return await lookups.last_check(session, plant_id)


async def any_checks(
    session: AsyncSession, plant_id: uuid.UUID, start: datetime | None, end: datetime | None
) -> bool:
    """Whether anything was checked in [start, end): "nothing failed" needs a check."""
    return await lookups.any_checks(session, plant_id, start, end)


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


# ---- What the plant's own data says, for Plant settings (ADR-015) ----------------------------


@dataclass(frozen=True, slots=True)
class Measured:
    station: str
    parameter: str
    unit: str | None


def limit_key(text: str) -> str:
    """ "Press force", "press_force" and "PRESS FORCE" name one measurement. Same rule as
    vocabulary.KEY, which does it in SQL."""
    return " ".join(text.replace("_", " ").split()).lower()


async def has_data(session: AsyncSession, plant_id: uuid.UUID) -> bool:
    """Whether the plant holds any time that was worked out with its time zone."""
    return await vocabulary.has_data(session, plant_id)


async def locations(session: AsyncSession, plant_id: uuid.UUID) -> list[tuple[str, int]]:
    """(location name, finished parts there)."""
    return await vocabulary.locations(session, plant_id)


async def defect_codes(session: AsyncSession, plant_id: uuid.UUID) -> list[tuple[str, int]]:
    """(defect code, parts rejected for it)."""
    return await vocabulary.defect_codes(session, plant_id)


async def serials_like(session: AsyncSession, plant_id: uuid.UUID, pattern: str) -> tuple[int, int]:
    """(finished parts whose serial matches the pattern, all finished parts)."""
    return await vocabulary.serials_like(session, plant_id, pattern)


async def part_nos(session: AsyncSession, plant_id: uuid.UUID) -> list[str]:
    return await vocabulary.part_nos(session, plant_id)


async def measured(session: AsyncSession, plant_id: uuid.UUID) -> list[Measured]:
    return [Measured(*r) for r in await vocabulary.measured(session, plant_id)]


async def staff_ids(session: AsyncSession, plant_id: uuid.UUID) -> list[str]:
    """Every operator and inspector ID in the plant's data."""
    return await vocabulary.staff_ids(session, plant_id)


# ---- Measurements over time, for the drift check ---------------------------------------------


@dataclass(frozen=True, slots=True)
class Series:
    """One measurement of one part number at one station and machine."""

    line: str
    station: str
    equipment_id: str | None
    parameter: str
    unit: str | None
    part_no: str | None


@dataclass(frozen=True, slots=True)
class Average:
    first_at: datetime
    last_at: datetime
    mean: float
    sd: float
    segment: int


@dataclass(frozen=True, slots=True)
class Cut:
    """A moment a series starts afresh. Without a parameter it is a tool change: it holds for
    every measurement at the station (and machine, when the plant named one)."""

    line: str
    station: str
    equipment_id: str | None
    at: datetime
    parameter: str | None = None
    unit: str | None = None
    part_no: str | None = None

    def hits(self, x: Series) -> bool:
        """Same rule as the CASE in series.averages."""
        if (self.line, self.station) != (x.line, x.station):
            return False
        if self.parameter is None:
            return None in (self.equipment_id, x.equipment_id) or (
                self.equipment_id == x.equipment_id
            )
        return (self.equipment_id, self.parameter, self.unit, self.part_no) == (
            x.equipment_id, x.parameter, x.unit, x.part_no
        )  # fmt: skip


@dataclass(frozen=True, slots=True)
class AnyChange:
    line: str | None
    station: str | None
    equipment_id: str | None
    kind: str  # "tool" for a row of a tool-change sheet, else one of CHANGE_KINDS
    before: str | None
    after: str | None
    at: datetime


@dataclass(frozen=True, slots=True)
class MeasuredPart:
    serial_no: str
    ts: datetime
    value: float
    outside: bool


async def averages(
    session: AsyncSession, plant_id: uuid.UUID, size: int, cuts: list[Cut]
) -> dict[Series, list[Average]]:
    rows = [asdict(c) | {"whole": c.parameter is None} for c in cuts]
    out: dict[Series, list[Average]] = {}
    async with bulk_read(session):
        found = await series.averages(session, plant_id, size, rows)
    for r in found:
        key = Series(**{k: r[k] for k in Series.__slots__})
        out.setdefault(key, []).append(Average(**{k: r[k] for k in Average.__slots__}))
    return out


async def all_changes(session: AsyncSession, plant_id: uuid.UUID) -> list[AnyChange]:
    return [AnyChange(**r) for r in await series.changes(session, plant_id)]


async def newest_value(session: AsyncSession, plant_id: uuid.UUID) -> datetime | None:
    """When the plant's newest measurement was taken; None without any."""
    return await series.newest_value(session, plant_id)


async def parts_measured(
    session: AsyncSession,
    plant_id: uuid.UUID,
    of: Series,
    start: datetime,
    end: datetime,
    low: float | None,
    high: float | None,
    *,
    limit: int,
    offset: int = 0,
) -> tuple[int, int, list[MeasuredPart]]:
    """(parts, how many outside the limits, one page): those outside the limits come first."""
    async with bulk_read(session):
        n, outside, rows = await series.parts(
            session, plant_id, asdict(of), start, end, low, high, limit=limit, offset=offset
        )
    return n, outside, [MeasuredPart(**r) for r in rows]


def limit_for(limits: list[LimitFor], of: Series) -> LimitFor | None:
    """The plant's limits for one series: same part, station, measurement and unit."""
    key = [limit_key(x or "") for x in (of.part_no, of.station, of.parameter, of.unit)]
    return next(
        (
            x
            for x in limits
            if [limit_key(y or "") for y in (x.part_no, x.station, x.parameter, x.unit)] == key
        ),
        None,
    )


async def histogram(
    session: AsyncSession,
    plant_id: uuid.UUID,
    of: Series,
    windows: list[tuple[datetime, datetime]],
    lo: float,
    step: float,
    low: float | None,
    high: float | None,
) -> tuple[list[tuple[int, int]], int, int]:
    """How one series' values fall in bins of `step` from `lo`, inside the given time windows:
    ([(bin, parts)], parts, parts outside the limits). A value loaded twice counts once."""
    async with bulk_read(session):
        found = await series.histogram(session, plant_id, asdict(of), windows, lo, step, low, high)
    return found


# ---- Rejected and checked parts (defect Pareto) ----------------------------------------------


@dataclass(frozen=True, slots=True)
class Rejected:
    week: str  # ISO week in the plant's time zone, "2026-W47"
    line: str | None
    station: str | None
    part_no: str | None
    defect_code: str | None  # as loaded; None: rejected with no code
    parts: int


@dataclass(frozen=True, slots=True)
class Checked:
    week: str
    dim: str  # plant, line, station or part_no
    value: str | None  # the line, station or part number; None for the plant
    parts: int


@dataclass(frozen=True, slots=True)
class RejectedPart:
    serial_no: str
    ts: datetime
    line: str | None
    station: str | None
    part_no: str | None
    remarks: str | None


async def newest_inspection(session: AsyncSession, plant_id: uuid.UUID) -> datetime | None:
    """When the plant's newest inspection result was taken; None without any."""
    return await rejected_sql.newest(session, plant_id)


async def rejects_and_checks(
    session: AsyncSession, plant_id: uuid.UUID, tz: str, since: datetime | None
) -> tuple[list[Rejected], list[Checked]]:
    """Rejected parts per week, line, station, part number and defect; parts checked per week for
    the plant and per line, station and part number. One result per part, station, check and
    time, the newest load winning; a part counts once per defect."""
    async with bulk_read(session):
        rej, chk = await rejected_sql.counts(session, plant_id, tz, since)
    return (
        [
            Rejected(
                r["week"], r["line"], r["station"], r["part_no"], r["defect_code"], int(r["parts"])
            )
            for r in rej
        ],
        [Checked(c["week"], c["dim"], c["value"], int(c["parts"])) for c in chk],
    )


async def rejected_parts(
    session: AsyncSession,
    plant_id: uuid.UUID,
    tz: str,
    since: datetime | None,
    codes: list[str] | None,
    where: tuple[str, str] | None,
    limit: int,
) -> tuple[int, list[RejectedPart]]:
    """Parts first rejected for a defect (any spelling in `codes`; None: no code), oldest first."""
    async with bulk_read(session):
        total, rows = await rejected_sql.rejected_parts(
            session, plant_id, tz, since, codes, where, limit
        )
    return total, [RejectedPart(**r) for r in rows]
