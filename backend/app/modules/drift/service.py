"""Public interface of the drift module; the only thing other modules may import.

A load or a rollback asks for a check in its own transaction (`ask`), and the API runs `check`
after it has answered. The check reads the whole plant again, so it doesn't matter in which order
files arrive. No AI: analytics.spc decides, and every number can be recalculated.
"""

import logging
import uuid
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from fastapi import BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.core.mail import Mail, Mailer, make_mailer
from app.core.permissions import Role
from app.core.tenancy import TenantContext
from app.modules.analytics import service as analytics
from app.modules.audit import service as audit
from app.modules.drift import repository
from app.modules.drift.models import DriftCheck, DriftWarning
from app.modules.identity import service as identity
from app.modules.identity.service import Actor, context_of
from app.modules.masterdata import service as masterdata
from app.modules.mesdata import service as mesdata
from app.modules.ncr import service as ncrs
from app.modules.notifications import service as notifications
from app.modules.tenancy import service as tenancy

log = logging.getLogger("ruveqalabs.drift")

NEAR = timedelta(hours=24)  # a change this long before a drift began may have to do with it
OLD = timedelta(days=14)  # a drift that ended this long ago is history, not a warning
NEWS = timedelta(days=7)  # nobody is emailed about a warning older than this
RETRY = timedelta(minutes=10)
POINTS = 240  # at most this many on a chart
SMALL = 60  # and in the list
BEFORE = 120  # averages shown from before the drift began

NOT_FOUND = AppError(
    404, "warning_not_found", "That warning doesn't exist or isn't in your plants."
)
CLOSED = AppError(409, "warning_closed", "Someone already closed this warning.")


# ---- The check --------------------------------------------------------------------------------


async def ask(s: AsyncSession, tenant_id: uuid.UUID, plant_id: uuid.UUID) -> None:
    """The plant's data changed: check it once this transaction commits."""
    await repository.ask(s, tenant_id, plant_id)


def later(
    tasks: BackgroundTasks,
    sessions: Sessions,
    settings: Settings,
    ctx: TenantContext,
    plant_id: uuid.UUID,
) -> None:
    """Check one plant after the API's answer is sent."""
    tasks.add_task(check, sessions, make_mailer(settings), ctx, plant_id, settings.app_url)


async def check(
    sessions: Sessions, mailer: Mailer | None, ctx: TenantContext, plant_id: uuid.UUID, app_url: str
) -> None:
    """Runs a check that waits, then emails. Never raises: it runs after the answer was sent, and a
    check that fails stays waiting."""
    try:
        async with tenant_transaction(sessions, ctx) as s:
            await _check(s, ctx.tenant_id, plant_id)
        if mailer:
            await _tell(sessions, mailer, ctx, plant_id, app_url)
    except Exception:
        log.exception("drift check failed", extra={"plant_id": str(plant_id)})
        async with tenant_transaction(sessions, ctx) as s:
            if row := await repository.check(s, plant_id, lock=True):
                row.tried_at = datetime.now(UTC)


async def _check(s: AsyncSession, tenant_id: uuid.UUID, plant_id: uuid.UUID) -> None:
    row = await repository.check(s, plant_id, lock=True)
    if row is None:  # loaded before this module existed
        await repository.ask(s, tenant_id, plant_id)
        row = await repository.check(s, plant_id, lock=True)
    assert row is not None
    if not row.waiting:
        return  # another one just did it
    newest = await mesdata.newest_value(s, plant_id)
    limits = await masterdata.limits(s, plant_id)
    changes = await mesdata.all_changes(s, plant_id)
    old = await repository.standing(s, plant_id)
    cuts = [
        mesdata.Cut(c.line, c.station, c.equipment_id, c.at)
        for c in changes
        if c.kind == "tool" and c.line and c.station
    ] + [_accepted(w) for w in old if _starts_afresh(w)]
    found = await mesdata.averages(s, plant_id, analytics.GROUP, cuts)

    row.watched, row.learning, kept = len(found), 0, set()
    for series, averages in found.items():
        mine = sorted((c for c in cuts if c.hits(series)), key=lambda c: c.at)
        groups = [analytics.Group(a.first_at, a.last_at, a.mean, a.sd, a.segment) for a in averages]
        forget = {i for i, c in enumerate(mine, 1) if c.parameter is not None}
        reading = analytics.read(groups, forget)
        row.learning += reading.normal is None
        limit = mesdata.limit_for(limits, series)
        for d in reading.drifts:
            ended = mine[d.segment].at if d.segment < len(mine) else None
            w = next(
                (
                    w
                    for w in old
                    if w.id not in kept and _series(w) == series
                    and w.started_at <= d.last_at and d.started_at <= w.last_at
                ),
                None,
            )  # fmt: skip
            if w:
                kept.add(w.id)
                if w.status != "open":
                    continue  # as it was when someone checked it
            elif ended and newest and newest - d.last_at > OLD:
                continue
            low, high = (limit.low, limit.high) if limit else (None, None)
            parts, outside, _ = await mesdata.parts_measured(
                s, plant_id, series, d.started_at, d.last_at, low, high, limit=0
            )
            values: dict[str, Any] = {
                "kind": d.kind, "after_change": d.after_change, "settled": d.settled,
                "started_at": d.started_at,
                "found_at": d.found_at, "last_at": d.last_at, "ended_at": ended,
                "normal": d.normal, "now": d.now, "low": low, "high": high,
                "parts": parts, "outside": outside,
                "changes": _near(changes, series, d), "chart": _chart(averages, d),
            }  # fmt: skip
            if w:
                for k, v in values.items():
                    setattr(w, k, v)
                continue
            w = DriftWarning(tenant_id=tenant_id, plant_id=plant_id, **asdict(series), **values)
            s.add(w)
            await s.flush()
            await audit.record(
                s,
                tenant_id=tenant_id,
                plant_id=plant_id,
                action="drift.found",
                entity_type="drift_warning",
                entity_id=w.id,
                actor_type="system",
                data={"station": w.station, "parameter": w.parameter, "kind": w.kind},
            )
    for w in old:
        if w.status == "open" and w.id not in kept:
            w.status = "removed"  # the data it rested on was rolled back
    row.waiting, row.newest_at = False, newest
    row.done_at = row.tried_at = datetime.now(UTC)


def _series(w: DriftWarning) -> mesdata.Series:
    return mesdata.Series(w.line, w.station, w.equipment_id, w.parameter, w.unit, w.part_no)


def _starts_afresh(w: DriftWarning) -> bool:
    """Checking a drift that goes on accepts the values: a new normal is learned from there. After
    a tool change, or once a drift has ended, that happens by itself."""
    return w.status == "checked" and w.ended_at is None and not w.settled


def _accepted(w: DriftWarning) -> mesdata.Cut:
    at = w.last_at + timedelta(microseconds=1)  # last_at itself was still the old stretch
    return mesdata.Cut(w.line, w.station, w.equipment_id, at, w.parameter, w.unit, w.part_no)


def _near(
    changes: list[mesdata.AnyChange], series: mesdata.Series, d: analytics.Drift
) -> list[dict[str, Any]]:
    """What changed there shortly before the drift was found, the closest to its start first."""
    near = [
        c
        for c in changes
        if d.started_at - NEAR <= c.at <= d.found_at
        and c.line in (None, series.line)
        and c.station in (None, series.station)
        and (None in (c.equipment_id, series.equipment_id) or c.equipment_id == series.equipment_id)
    ]
    near.sort(key=lambda c: abs(c.at - d.started_at))
    return [
        {"kind": c.kind, "before": c.before, "after": c.after, "at": c.at.isoformat()}
        for c in near[:5]
    ]


def _chart(averages: list[mesdata.Average], d: analytics.Drift) -> list[list[Any]]:
    """Averages from before the drift to its newest part, thinned by averaging neighbours."""
    upto = [a for a in averages if a.last_at <= d.last_at]
    first = next((i for i, a in enumerate(upto) if a.last_at >= d.started_at), len(upto))
    shown = upto[max(0, first - BEFORE) :]
    step = -(-len(shown) // POINTS) or 1
    out = []
    for i in range(0, len(shown), step):
        some = shown[i : i + step]
        out.append([some[-1].last_at.isoformat(), round(sum(a.mean for a in some) / len(some), 4)])
    return out


async def raised_as(s: AsyncSession, ncr_id: uuid.UUID) -> tuple[datetime, str] | None:
    """When the drift behind this NCR began, and what it says, for the NCR's suspect range."""
    w = await repository.raised_as(s, ncr_id)
    return (w.started_at, says(w)) if w else None


# ---- The email --------------------------------------------------------------------------------


def name_of(w: DriftWarning) -> str:
    """ "press_force" at ST20 -> "Press force at ST20" """
    words = " ".join(w.parameter.replace("_", " ").split())
    return f"{words[:1].upper()}{words[1:]} at {w.station}"


def says(w: DriftWarning) -> str:
    way = "up" if w.now > w.normal else "down"
    return f"{name_of(w)} {'jumped' if w.kind == 'jump' else 'is creeping'} {way}"


def write(
    warnings: list[DriftWarning], to: identity.Contact, plant: tenancy.PlantInfo, app_url: str
) -> Mail:
    """No part numbers, customers or staff: an email leaves our access control."""
    url = app_url.rstrip("/")
    lines = []
    for w in warnings:
        since = w.started_at.astimezone(ZoneInfo(plant.time_zone)).strftime("%-d %B, %H:%M")
        state = ""
        if w.low is not None or w.high is not None:
            state = (
                f" {w.outside:,} of {w.parts:,} parts {'is' if w.outside == 1 else 'are'} outside"
                " the limits."
                if w.outside
                else " All parts are still within the limits."
            )
        lines.append(f"{says(w)}\nSince {since}.{state}\n{url}/quality/drift/{w.id}\n")
    n = len(warnings)
    return Mail(
        to=to.email,
        subject=says(warnings[0]) if n == 1 else f"{n} measurements are drifting at {plant.name}",
        text=(
            f"Hello {to.name},\n\n{plant.name}\n\n" + "\n".join(lines) + "\n"
            "You get this because you are a quality engineer at this plant. "
            f"To stop these emails: {url}/quality/drift\n"
        ),
    )


async def _tell(
    sessions: Sessions, mailer: Mailer, ctx: TenantContext, plant_id: uuid.UUID, app_url: str
) -> None:
    async with tenant_transaction(sessions, ctx) as s:
        since = datetime.now(UTC) - NEWS
        news = {
            w.id: w
            for w in await repository.warnings(s, [plant_id], "open", 100)
            if w.ended_at is None and w.created_at >= since
        }
        if not news:
            return
        (plant,) = await tenancy.plants(s, [plant_id])
        staff = [
            user
            for user, at in (await tenancy.members(s, [plant_id])).items()
            if Role.QUALITY_ENGINEER in at.get(plant_id, [])
        ]
        people = await identity.contacts(s, staff)
    for person in people:
        # One transaction each, so a later failure can't undo what was sent.
        async with tenant_transaction(sessions, ctx) as s:
            await repository.check(s, plant_id, lock=True)  # two checks never email side by side
            ids = (await notifications.not_told(s, list(news), [person.user_id])).get(
                person.user_id, []
            )
            if ids:
                await notifications.send_drift(
                    s,
                    mailer,
                    write([news[i] for i in ids], person, plant, app_url),
                    tenant_id=ctx.tenant_id,
                    plant_id=plant_id,
                    user_id=person.user_id,
                    warning_ids=ids,
                )


# ---- What the screens ask ---------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class PlantState:
    plant_id: uuid.UUID
    name: str
    time_zone: str
    checking: bool
    failed: bool
    newest_at: datetime | None  # how new the data is
    watched: int
    learning: int


@dataclass(frozen=True, slots=True)
class WarningInfo:
    id: uuid.UUID
    plant_id: uuid.UUID
    line: str | None
    station: str
    equipment_id: str | None
    parameter: str
    unit: str | None
    part_no: str | None
    kind: str
    after_change: bool
    settled: bool
    started_at: datetime
    found_at: datetime
    last_at: datetime
    ended_at: datetime | None
    normal: float
    now: float
    low: float | None
    high: float | None
    parts: int
    outside: int
    changes: list[dict[str, Any]]
    chart: list[list[Any]]
    status: str
    checked_at: datetime | None
    checked_by: str | None
    reason: str | None
    ncr_id: uuid.UUID | None


@dataclass(frozen=True, slots=True)
class Overview:
    plants: list[PlantState]
    open: list[WarningInfo]
    checked: list[WarningInfo]
    emails_on: bool
    due: list[uuid.UUID]  # plants whose check has to be started


def _info(w: DriftWarning, names: dict[uuid.UUID, str]) -> WarningInfo:
    d = {k: getattr(w, k) for k in WarningInfo.__slots__}
    by = names.get(w.checked_by) if w.checked_by else None
    return WarningInfo(**d | {"line": mesdata.named_line(w.line), "checked_by": by})


def _small(w: WarningInfo) -> WarningInfo:
    """With few enough points for the picture in the list."""
    step = -(-len(w.chart) // SMALL) or 1
    return replace(w, chart=w.chart[::-step][::-1])


def _due(row: DriftCheck | None, now: datetime) -> bool:
    if row is None:
        return True
    return row.waiting and (row.tried_at is None or now - row.tried_at > RETRY)


async def overview(sessions: Sessions, actor: Actor) -> Overview:
    ids, now = list(actor.plant_ids), datetime.now(UTC)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        rows = await repository.checks(s, ids)
        new = [p for p in ids if p not in rows and await mesdata.newest_value(s, p)]
        due = [p for p in ids if p in rows and _due(rows[p], now)] + new
        opened = await repository.warnings(s, ids, "open", 200)
        checked = await repository.warnings(s, ids, "checked", 20)
        names = await identity.user_labels(s, [w.checked_by for w in checked if w.checked_by])
        plants = [
            PlantState(
                p.id, p.name, p.time_zone,
                p.id in due or bool(r and r.waiting and not r.tried_at),
                bool(r and r.waiting and r.tried_at) and p.id not in due,
                r.newest_at if r else None, r.watched if r else 0, r.learning if r else 0,
            )
            for p in await tenancy.plants(s, ids)
            for r in [rows.get(p.id)]
        ]  # fmt: skip
        on = await notifications.drift_emails_on(s, actor.user_id)
    return Overview(
        plants,
        [_small(_info(w, {})) for w in opened],
        [_small(_info(w, names)) for w in checked],
        on,
        due,
    )


async def open_count(sessions: Sessions, actor: Actor) -> int:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        return await repository.open_count(s, list(actor.plant_ids))


async def _visible(
    s: AsyncSession, actor: Actor, warning_id: uuid.UUID, *, lock: bool = False
) -> DriftWarning:
    w = await repository.warning(s, list(actor.plant_ids), warning_id, lock=lock)
    if w is None:
        raise NOT_FOUND
    return w


async def get(
    sessions: Sessions, actor: Actor, warning_id: uuid.UUID
) -> tuple[WarningInfo, tenancy.PlantInfo]:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        w = await _visible(s, actor, warning_id)
        names = await identity.user_labels(s, [w.checked_by] if w.checked_by else [])
        (plant,) = await tenancy.plants(s, [w.plant_id])
        return _info(w, names), plant


async def parts(
    sessions: Sessions, actor: Actor, warning_id: uuid.UUID, *, limit: int, offset: int
) -> tuple[int, int, list[mesdata.MeasuredPart]]:
    """The parts to check: made since the drift began, those outside the limits first."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        w = await _visible(s, actor, warning_id)
        return await mesdata.parts_measured(
            s, w.plant_id, _series(w), w.started_at, w.last_at, w.low, w.high,
            limit=limit, offset=offset,
        )  # fmt: skip


async def close(
    sessions: Sessions,
    actor: Actor,
    warning_id: uuid.UUID,
    *,
    reason: str,
    ncr_id: uuid.UUID | None,
    ip: str | None,
) -> tuple[WarningInfo, tenancy.PlantInfo]:
    """Mark a warning as checked. If the drift goes on, the values are the new normal from here,
    so the plant is checked again."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        w = await _visible(s, actor, warning_id)
        check_row = await repository.check(s, w.plant_id, lock=True)  # same order as a check
        w = await _visible(s, actor, warning_id, lock=True)
        await s.refresh(w)
        if w.status != "open":
            raise CLOSED
        if ncr_id and (await ncrs.load_ncr(s, actor, ncr_id)).plant_id != w.plant_id:
            raise AppError(422, "other_plant", "That NCR belongs to another plant.")
        w.status, w.checked_at, w.checked_by = "checked", datetime.now(UTC), actor.user_id
        w.reason, w.ncr_id = reason, ncr_id
        if check_row and _starts_afresh(w):
            check_row.waiting, check_row.tried_at = True, None
        await s.flush()
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=w.plant_id,
            action="drift.checked",
            entity_type="drift_warning",
            entity_id=w.id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"reason": reason} | ({"ncr_id": str(ncr_id)} if ncr_id else {}),
            ip=ip,
        )
    return await get(sessions, actor, warning_id)


async def set_emails(sessions: Sessions, actor: Actor, on: bool) -> None:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        await notifications.set_drift_emails(s, actor.tenant_id, actor.user_id, on)
