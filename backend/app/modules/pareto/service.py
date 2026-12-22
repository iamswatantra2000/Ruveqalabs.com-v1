"""Public interface of the pareto module; the only thing other modules may import.

No tables of its own and no AI: worked out when someone opens the page, from the plant's
inspection results (mesdata: one result per part and check, the newest load winning) and defect
codes (masterdata: the many ways a file writes one defect become one code). The rules are in
analytics.pareto. Plan: docs/plans/defect-pareto.md.
"""

import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.modules.analytics.service import pareto as rules
from app.modules.audit import service as audit
from app.modules.identity.service import Actor, context_of
from app.modules.masterdata import service as masterdata
from app.modules.mesdata import service as mesdata
from app.modules.tenancy import service as tenancy

PERIODS = (4, 13)  # weeks back from the newest inspection result; None means all the data
DIMS = ("line", "station", "part_no")
NO_CODE = "no-code"  # the defect page of rejects with no defect code
SHOWN = 10  # rejected parts listed on a defect's page
ALL = 1000  # "Show all": the most one page lists

NOT_FOUND = AppError(404, "defect_not_found", "No rejected parts for this defect here.")
BAD_PERIOD = AppError(422, "bad_period", "Choose 4 or 13 weeks, or all the data.")
BAD_WHERE = AppError(422, "bad_where", "Narrow by one line, station or part number at a time.")


@dataclass(frozen=True, slots=True)
class Bar:
    code: str | None  # None: rejected with no defect code
    name: str | None
    parts: int
    share: float
    running: float
    rate: float | None  # per 1,000 parts checked
    rising: bool


@dataclass(frozen=True, slots=True)
class Choices:
    lines: list[str]
    stations: list[str]
    part_nos: list[str]


@dataclass(frozen=True, slots=True)
class Overview:
    weeks: int | None
    where: tuple[str, str] | None
    says: str
    judged: bool  # False: too few weeks to say what is rising
    latest_week: str | None
    bars: list[Bar]
    choices: Choices
    first_week: str | None  # ISO weeks with parts checked, "2026-W46"
    last_week: str | None
    time_zone: str


@dataclass(frozen=True, slots=True)
class Count:
    name: str
    parts: int


@dataclass(frozen=True, slots=True)
class Part:
    serial_no: str
    plant_id: uuid.UUID
    plant_code: str
    at: datetime
    line: str | None
    station: str | None
    part_no: str | None
    remarks: str | None


@dataclass(frozen=True, slots=True)
class Detail:
    weeks: int | None
    where: tuple[str, str] | None
    judged: bool
    latest_week: str | None
    bar: Bar
    before_rate: float | None  # the earlier weeks' pooled rate, when judged
    trend: list[rules.WeekPoint]
    stations: list[Count]
    part_nos: list[Count]
    total: int
    parts: list[Part]
    time_zone: str


@dataclass(slots=True)
class _Plant:
    info: tenancy.PlantInfo
    since: datetime | None
    defects: masterdata.Defects
    rejected: list[mesdata.Rejected]
    checked: list[mesdata.Checked]


def where_of(line: str | None, station: str | None, part_no: str | None) -> tuple[str, str] | None:
    given = [(d, v) for d, v in zip(DIMS, (line, station, part_no), strict=True) if v]
    if len(given) > 1:
        raise BAD_WHERE
    return given[0] if given else None


def _check(weeks: int | None) -> None:
    if weeks is not None and weeks not in PERIODS:
        raise BAD_PERIOD


async def _load(s: AsyncSession, actor: Actor, weeks: int | None) -> list[_Plant]:
    out = []
    for plant in await tenancy.plants(s, list(actor.plant_ids)):
        newest = await mesdata.newest_inspection(s, plant.id)
        if newest is None:
            continue
        since = newest - timedelta(weeks=weeks) if weeks else None
        rej, chk = await mesdata.rejects_and_checks(s, plant.id, plant.time_zone, since)
        out.append(_Plant(plant, since, await masterdata.defects(s, plant.id), rej, chk))
    return out


def _code(p: _Plant, raw: str | None) -> str | None:
    return (p.defects.code(raw) or raw.strip().upper()) if raw else None


def _matches(r: mesdata.Rejected, where: tuple[str, str] | None) -> bool:
    return where is None or getattr(r, where[0]) == where[1]


def _counts(
    plants: list[_Plant], where: tuple[str, str] | None
) -> tuple[list[rules.Reject], dict[str, int]]:
    rejects = [
        rules.Reject(r.week, _code(p, r.defect_code), r.parts)
        for p in plants
        for r in p.rejected
        if _matches(r, where)
    ]
    dim, value = where or ("plant", None)
    checked: dict[str, int] = {}
    for p in plants:
        for c in p.checked:
            if c.dim == dim and c.value == value:
                checked[c.week] = checked.get(c.week, 0) + c.parts
    return rejects, checked


def _name(plants: list[_Plant], code: str | None) -> str | None:
    return next((n for p in plants if code and (n := p.defects.name(code))), None)


def _bars(plants: list[_Plant], rejects: list[rules.Reject], checked: dict[str, int]) -> list[Bar]:
    return [
        Bar(b.defect, _name(plants, b.defect), b.parts, b.share, b.running, b.rate, b.rising)
        for b in rules.pareto(rejects, checked)
    ]


def _choices(plants: list[_Plant]) -> Choices:
    seen: dict[str, set[str]] = {d: set() for d in DIMS}
    for p in plants:
        for c in p.checked:
            if c.dim in seen and c.value:
                seen[c.dim].add(c.value)
    return Choices(*(sorted(seen[d]) for d in DIMS))


def _zone(plants: list[_Plant]) -> str:
    return plants[0].info.time_zone if plants else "UTC"


async def overview(
    sessions: Sessions, actor: Actor, weeks: int | None, where: tuple[str, str] | None
) -> Overview:
    _check(weeks)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        plants = await _load(s, actor, weeks)
    rejects, checked = _counts(plants, where)
    up = rules.rising(rejects, checked)
    weeks_seen = sorted(w for w, n in checked.items() if n)
    return Overview(
        weeks, where, rules.says(rules.pareto(rejects, checked)), up.judged, up.week,
        _bars(plants, rejects, checked), _choices(plants),
        weeks_seen[0] if weeks_seen else None, weeks_seen[-1] if weeks_seen else None,
        _zone(plants),
    )  # fmt: skip


async def detail(
    sessions: Sessions,
    actor: Actor,
    code: str,
    weeks: int | None,
    where: tuple[str, str] | None,
    *,
    all_parts: bool = False,
) -> Detail:
    _check(weeks)
    wanted: str | None = None if code == NO_CODE else code.strip().upper()
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        plants = await _load(s, actor, weeks)
        rejects, checked = _counts(plants, where)
        bar = next((b for b in _bars(plants, rejects, checked) if b.code == wanted), None)
        if bar is None:
            raise NOT_FOUND
        total, parts = 0, []
        for p in plants:
            spellings = None if wanted is None else p.defects.written(wanted)
            n, found = await mesdata.rejected_parts(
                s,
                p.info.id,
                p.info.time_zone,
                p.since,
                spellings,
                where,
                ALL if all_parts else SHOWN,
            )
            total += n
            parts += [
                Part(
                    x.serial_no,
                    p.info.id,
                    p.info.code,
                    x.ts,
                    x.line,
                    x.station,
                    x.part_no,
                    x.remarks,
                )
                for x in found
            ]
    up = rules.rising(rejects, checked)
    before_rate = None
    if up.judged and up.week:
        earlier = [w for w in checked if w < up.week]
        n_before = sum(r.parts for r in rejects if r.defect == wanted and r.week in earlier)
        checked_before = sum(checked[w] for w in earlier)
        before_rate = round(rules.PER * n_before / checked_before, 2) if checked_before else None
    stations: dict[str, int] = {}
    part_nos: dict[str, int] = {}
    for p in plants:
        for r in p.rejected:
            if _matches(r, where) and _code(p, r.defect_code) == wanted:
                stations[r.station or "Unknown"] = stations.get(r.station or "Unknown", 0) + r.parts
                part_nos[r.part_no or "Unknown"] = part_nos.get(r.part_no or "Unknown", 0) + r.parts
    return Detail(
        weeks, where, up.judged, up.week, bar, before_rate,
        rules.trend(rejects, checked, wanted), _ordered(stations), _ordered(part_nos), total,
        sorted(parts, key=lambda x: (x.at, x.serial_no))[: ALL if all_parts else SHOWN],
        _zone(plants),
    )  # fmt: skip


def _ordered(d: dict[str, int]) -> list[Count]:
    return [Count(k, v) for k, v in sorted(d.items(), key=lambda x: (-x[1], x[0]))]


async def download(
    sessions: Sessions,
    actor: Actor,
    weeks: int | None,
    where: tuple[str, str] | None,
    *,
    ip: str | None,
) -> list[Bar]:
    """The Pareto for a CSV. Every download is in the audit trail (Elena's condition)."""
    found = await overview(sessions, actor, weeks, where)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            action="pareto.downloaded",
            entity_type="pareto",
            actor_type="user",
            actor_id=actor.user_id,
            data={"weeks": weeks, "where": list(where) if where else None, "rows": len(found.bars)},
            ip=ip,
        )
    return found.bars
