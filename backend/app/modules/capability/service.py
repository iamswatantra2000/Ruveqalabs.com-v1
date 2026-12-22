"""Public interface of the capability module; the only thing other modules may import.

No tables of its own and no AI: worked out when someone opens the page, from the plant's
measurements (mesdata, the same groups of 25 the drift check uses) and limits (masterdata).
Each tool is its own row: a tool change starts a new segment, and segments made with the same
tool are measured together. The rules are in analytics.capability.
"""

import base64
import json
import uuid
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from math import ceil, floor, log10
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.modules.analytics import service as analytics
from app.modules.audit import service as audit
from app.modules.identity.service import Actor, context_of
from app.modules.masterdata import service as masterdata
from app.modules.mesdata import service as mesdata
from app.modules.tenancy import service as tenancy

PERIODS = (4, 13)  # weeks back from the newest measurement; None means all the data
BINS = 24  # about this many bars across the limits

NOT_FOUND = AppError(404, "capability_not_found", "No measurement like this here.")
BAD_PERIOD = AppError(422, "bad_period", "Choose 4 or 13 weeks, or all the data.")


@dataclass(frozen=True, slots=True)
class Row:
    id: str
    plant_id: uuid.UUID
    plant_code: str
    line: str
    station: str
    equipment_id: str | None
    parameter: str
    unit: str | None
    part_no: str | None
    tool: str | None  # None when the station has no recorded tool changes
    low: float | None
    high: float | None
    parts: int
    mean: float | None
    cp: float | None
    cpk: float | None
    pp: float | None
    ppk: float | None
    level: str  # good, fair, poor, unknown
    why: str  # capable, spread, off_centre, too_few, no_limits
    near: str | None
    says: str
    first_at: datetime
    last_at: datetime


@dataclass(frozen=True, slots=True)
class Overview:
    weeks: int | None
    rows: list[Row]  # worst Cpk first; rows without a number last


@dataclass(frozen=True, slots=True)
class Bin:
    start: float
    end: float
    parts: int


@dataclass(frozen=True, slots=True)
class Change:
    at: datetime
    before: str | None
    after: str | None
    before_cpk: float | None  # the previous tool's Cpk in the same period, when it has one


@dataclass(frozen=True, slots=True)
class Detail:
    weeks: int | None
    time_zone: str
    row: Row
    sd_within: float | None
    sd_overall: float | None
    care: bool
    outside: int
    bins: list[Bin]
    trend: list[analytics.WeekPoint]
    change: Change | None


@dataclass(slots=True)
class _Found:
    series: mesdata.Series
    tool: str | None
    groups: list[analytics.Group]
    starts: list[mesdata.AnyChange]  # changes that put this tool in, oldest first


def _key(plant_id: uuid.UUID, s: mesdata.Series, tool: str | None) -> str:
    raw = json.dumps(
        [str(plant_id), s.line, s.station, s.equipment_id, s.parameter, s.unit, s.part_no, tool]
    )
    return base64.urlsafe_b64encode(raw.encode()).decode().rstrip("=")


def _unkey(key: str) -> tuple[uuid.UUID, mesdata.Series, str | None]:
    try:
        p, line, station, eq, param, unit, part, tool = json.loads(
            base64.urlsafe_b64decode(key + "=" * (-len(key) % 4))
        )
        return uuid.UUID(p), mesdata.Series(line, station, eq, param, unit, part), tool
    except (ValueError, TypeError) as e:
        raise NOT_FOUND from e


def _since(weeks: int | None, newest: datetime) -> datetime | None:
    if weeks is not None and weeks not in PERIODS:
        raise BAD_PERIOD
    return newest - timedelta(weeks=weeks) if weeks else None


async def _found(s: AsyncSession, plant_id: uuid.UUID, weeks: int | None) -> list[_Found]:
    newest = await mesdata.newest_value(s, plant_id)
    if newest is None:
        return []
    since = _since(weeks, newest)
    changes = [
        c
        for c in await mesdata.all_changes(s, plant_id)
        if c.kind == "tool" and c.line and c.station
    ]
    cuts = [(mesdata.Cut(c.line, c.station, c.equipment_id, c.at), c) for c in changes]  # type: ignore[arg-type]
    found = await mesdata.averages(s, plant_id, analytics.GROUP, [c for c, _ in cuts])
    out: list[_Found] = []
    for series, averages in found.items():
        mine = sorted((x for x in cuts if x[0].hits(series)), key=lambda x: x[0].at)
        by_tool: dict[str | None, _Found] = {}
        for a in averages:
            if since and a.first_at < since:
                continue
            tool = (
                (mine[a.segment - 1][1].after if a.segment else mine[0][1].before) if mine else None
            )
            f = by_tool.setdefault(tool, _Found(series, tool, [], []))
            f.groups.append(analytics.Group(a.first_at, a.last_at, a.mean, a.sd, a.segment))
            if a.segment and mine[a.segment - 1][1] not in f.starts:
                f.starts.append(mine[a.segment - 1][1])
        out.extend(by_tool.values())
    return out


def _row(
    plant: tenancy.PlantInfo, f: _Found, limits: list[mesdata.LimitFor]
) -> tuple[Row, analytics.Capability]:
    lim = mesdata.limit_for(limits, f.series)
    low, high = (lim.low, lim.high) if lim else (None, None)
    c = analytics.measure(f.groups, low, high)
    s = f.series
    return Row(
        _key(plant.id, s, f.tool), plant.id, plant.code, s.line, s.station, s.equipment_id,
        s.parameter, s.unit, s.part_no, f.tool, low, high, c.parts, c.mean, c.cp, c.cpk, c.pp,
        c.ppk, c.level, c.why, c.near, analytics.says(c, s.unit or ""),
        f.groups[0].first_at, f.groups[-1].last_at,
    ), c  # fmt: skip


def _order(r: Row) -> tuple[int, float]:
    return (0, r.cpk) if r.cpk is not None else (1, 0.0)


async def overview(sessions: Sessions, actor: Actor, weeks: int | None) -> Overview:
    if weeks is not None and weeks not in PERIODS:
        raise BAD_PERIOD
    rows: list[Row] = []
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        for plant in await tenancy.plants(s, list(actor.plant_ids)):
            limits = await masterdata.limits(s, plant.id)
            rows += [_row(plant, f, limits)[0] for f in await _found(s, plant.id, weeks)]
    return Overview(weeks, sorted(rows, key=_order))


def _step(span: float, fit: float | None) -> float:
    """A round bin width (1, 2, 2.5 or 5 times a power of ten) near span / BINS. With both
    limits it must divide their distance, so no bar straddles a limit."""
    raw = span / BINS
    p: float = 10.0 ** floor(log10(raw))
    steps = [m * p for m in (0.5, 1, 2, 2.5, 5, 10)]
    if fit is not None:
        fitting = [x for x in steps if abs(fit / x - round(fit / x)) < 1e-6]
        steps = fitting or steps
    return min(steps, key=lambda x: abs(x - raw))


async def detail(sessions: Sessions, actor: Actor, key: str, weeks: int | None) -> Detail:
    plant_id, series, tool = _unkey(key)
    if plant_id not in actor.plant_ids:
        raise NOT_FOUND
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        (plant,) = await tenancy.plants(s, [plant_id])
        limits = await masterdata.limits(s, plant_id)
        found = [f for f in await _found(s, plant_id, weeks) if f.series == series]
        f = next((x for x in found if x.tool == tool), None)
        if f is None:
            raise NOT_FOUND
        row, c = _row(plant, f, limits)
        sd = c.sd_overall or (f.groups[0].sd if f.groups else 0.0) or 1.0
        mean = c.mean if c.mean is not None else f.groups[0].mean
        if row.low is not None and row.high is not None:
            span = max(row.high - row.low, 8 * sd)
        else:
            span = 8 * sd
        both = row.low is not None and row.high is not None
        step = _step(span, row.high - row.low if both else None)  # type: ignore[operator]
        start = min(x for x in (row.low, mean - 4 * sd) if x is not None)
        anchor = row.low if row.low is not None else (row.high if row.high is not None else 0.0)
        lo = anchor - ceil((anchor - start) / step) * step  # a bin edge on the limit
        windows: dict[int, tuple[datetime, datetime]] = {}
        for g in f.groups:
            a, b = windows.get(g.segment, (g.first_at, g.last_at))
            windows[g.segment] = (min(a, g.first_at), max(b, g.last_at))
        counted, _, outside = await mesdata.histogram(
            s, plant_id, series, list(windows.values()), lo, step, row.low, row.high
        )
        bins = [Bin(round(lo + b * step, 6), round(lo + (b + 1) * step, 6), n) for b, n in counted]
        c = analytics.measure(f.groups, row.low, row.high, outside=outside)
        row = replace(row, says=analytics.says(c, series.unit or ""))
        change = None
        if f.starts:
            last = f.starts[-1]
            prev = next((x for x in found if x.tool == last.before and x.tool != tool), None)
            before_cpk = _row(plant, prev, limits)[1].cpk if prev else None
            change = Change(last.at, last.before, last.after, before_cpk)
        trend = analytics.by_week(f.groups, row.low, row.high, ZoneInfo(plant.time_zone))
    return Detail(
        weeks, plant.time_zone, row, c.sd_within, c.sd_overall, c.care, outside, bins, trend,
        change,
    )  # fmt: skip


async def download(
    sessions: Sessions, actor: Actor, weeks: int | None, *, ip: str | None
) -> list[Row]:
    """The list for a CSV. Every download is in the audit trail (Elena's condition)."""
    found = await overview(sessions, actor, weeks)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            action="capability.downloaded",
            entity_type="capability",
            actor_type="user",
            actor_id=actor.user_id,
            data={"weeks": weeks, "rows": len(found.rows)},
            ip=ip,
        )
    return found.rows
