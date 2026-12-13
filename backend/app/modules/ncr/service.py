"""Public interface of the ncr module; the only thing other modules may import.

Raise an NCR (number per plant and year), trace it, confirm the suspect range (D3) and tick the
containment tasks. Status moves only through TRANSITIONS:

    draft -> investigating -> contained        (later slices: -> in_review -> ... -> closed)
"""

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.modules.audit import service as audit
from app.modules.identity.service import Actor, context_of, user_labels
from app.modules.investigation import service as investigation
from app.modules.ncr import repository
from app.modules.ncr.models import ContainmentTask, Ncr, NcrItem
from app.modules.tenancy import service as tenancy

NOT_FOUND = AppError(404, "ncr_not_found", "That NCR doesn't exist or isn't in your plants.")
TASK_NOT_FOUND = AppError(404, "task_not_found", "That task doesn't exist or isn't in your plants.")

TRANSITIONS: frozenset[tuple[str, str]] = frozenset(
    {("draft", "investigating"), ("investigating", "contained")}
)
MAX_SERIALS = 500


@dataclass(frozen=True, slots=True)
class NcrInfo:
    id: uuid.UUID
    number: str
    title: str
    status: str
    plant_id: uuid.UUID
    plant_code: str
    customer: str | None
    complaint_ref: str | None
    part_no: str | None
    line: str | None
    defect_code: str | None
    returned: int
    created_by: uuid.UUID
    created_at: datetime
    contained_at: datetime | None


@dataclass(frozen=True, slots=True)
class TaskInfo:
    id: uuid.UUID
    ncr_id: uuid.UUID
    kind: str
    location: str
    title: str
    parts: int
    status: str
    done_by: str | None
    done_at: datetime | None
    note: str | None


@dataclass(frozen=True, slots=True)
class NcrDetail:
    ncr: NcrInfo
    description: str | None
    serials: list[str]
    containment: dict[str, Any] | None
    contained_by: str | None
    tasks: list[TaskInfo] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class FloorTask:
    task: TaskInfo
    ncr_number: str
    ncr_title: str
    part_no: str | None
    first_serial: str | None
    last_serial: str | None


def _info(ncr: Ncr, codes: dict[uuid.UUID, str], returned: int) -> NcrInfo:
    return NcrInfo(
        ncr.id,
        ncr.number,
        ncr.title,
        ncr.status,
        ncr.plant_id,
        codes[ncr.plant_id],
        ncr.customer,
        ncr.complaint_ref,
        ncr.part_no,
        ncr.line,
        ncr.defect_code,
        returned,
        ncr.created_by,
        ncr.created_at,
        ncr.contained_at,
    )


def _task(t: ContainmentTask, labels: dict[uuid.UUID, str]) -> TaskInfo:
    return TaskInfo(
        t.id,
        t.ncr_id,
        t.kind,
        t.location,
        t.title,
        t.parts,
        t.status,
        labels.get(t.done_by) if t.done_by else None,
        t.done_at,
        t.note,
    )


def number_prefix(plant_code: str, year: int) -> str:
    return f"NCR-{plant_code}-{year}-"


def _move(ncr: Ncr, to: str) -> str:
    """Apply one state-machine step; anything not in TRANSITIONS is a 409."""
    if (ncr.status, to) not in TRANSITIONS:
        raise AppError(
            409,
            "bad_transition",
            f"An NCR that is {ncr.status} can't become {to}.",
            {"status": ncr.status},
        )
    before, ncr.status = ncr.status, to
    ncr.updated_at = datetime.now(UTC)
    return before


async def _audit(
    s: AsyncSession, actor: Actor, ncr: Ncr, action: str, data: dict[str, Any], ip: str | None
) -> None:
    await audit.record(
        s,
        tenant_id=actor.tenant_id,
        plant_id=ncr.plant_id,
        action=action,
        entity_type="ncr",
        entity_id=ncr.id,
        actor_type="user",
        actor_id=actor.user_id,
        data=data,
        ip=ip,
    )


def _unknown_error(unknown: list[str]) -> AppError:
    shown = ", ".join(unknown[:5]) + (" …" if len(unknown) > 5 else "")
    return AppError(
        422,
        "unknown_serials",
        f"{len(unknown)} serial{'s' if len(unknown) != 1 else ''} not found in this plant's data: "
        f"{shown}. Remove or correct them.",
        {"unknown": unknown},
    )


async def check_serials(
    sessions: Sessions, actor: Actor, *, plant_id: uuid.UUID, serials: list[str]
) -> investigation.SerialCheck:
    """For the New NCR form: which pasted serials the plant's MES data knows."""
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        return await investigation.check_serials(s, plant_id, serials[:MAX_SERIALS])


async def defect_rejects(
    sessions: Sessions,
    actor: Actor,
    *,
    plant_id: uuid.UUID,
    defect_code: str,
    import_id: uuid.UUID | None = None,
) -> investigation.DefectRejects:
    """For the New NCR form: the parts the plant rejected for this defect, to confirm."""
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        return await investigation.defect_rejects(
            s, plant_id, defect_code, import_id=import_id, limit=MAX_SERIALS
        )


async def raise_ncr(
    sessions: Sessions,
    actor: Actor,
    *,
    plant_id: uuid.UUID,
    title: str,
    ip: str | None,
    customer: str | None = None,
    complaint_ref: str | None = None,
    part_no: str | None = None,
    defect_code: str | None = None,
    description: str | None = None,
    serials: list[str] | None = None,
    investigate: bool = False,
) -> NcrInfo:
    """Create an NCR; with `investigate` it starts investigating at once, which needs at
    least one serial and every serial known. `actor` comes from require(Action.RAISE_NCR)."""
    actor.check_plant(plant_id)
    serials = investigation.normalise(serials or [])[:MAX_SERIALS]
    if investigate and not serials:
        raise AppError(422, "serials_required", "Add at least one affected serial to investigate.")
    year = datetime.now(UTC).year  # UTC year; plant time zones arrive with plant settings
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        line = None
        if serials:
            check = await investigation.check_serials(s, plant_id, serials)
            if check.unknown and investigate:
                raise _unknown_error(check.unknown)
            if investigate and len(check.lines) > 1:
                raise AppError(
                    422,
                    "several_lines",
                    f"These serials come from lines {', '.join(check.lines)}. "
                    "Raise one NCR per line.",
                )
            line = check.lines[0] if len(check.lines) == 1 else None
            part_no = part_no or (check.part_nos[0] if len(check.part_nos) == 1 else None)
        (plant,) = await tenancy.plants(s, [plant_id])
        prefix = number_prefix(plant.code, year)
        await repository.lock_number_series(s, f"ncr:{actor.tenant_id}:{plant_id}:{year}")
        seq = await repository.last_sequence(s, prefix) + 1
        ncr = await repository.insert(
            s,
            Ncr(
                tenant_id=actor.tenant_id,
                plant_id=plant_id,
                number=f"{prefix}{seq:03d}",
                title=title,
                customer=customer,
                complaint_ref=complaint_ref,
                part_no=part_no,
                line=line,
                defect_code=defect_code,
                description=description,
                created_by=actor.user_id,
            ),
        )
        if serials:
            await repository.add_all(
                s,
                [
                    NcrItem(
                        tenant_id=actor.tenant_id,
                        plant_id=plant_id,
                        ncr_id=ncr.id,
                        position=i,
                        serial_no=sn,
                    )
                    for i, sn in enumerate(serials)
                ],
            )
        await _audit(
            s,
            actor,
            ncr,
            "ncr.created",
            {
                "number": ncr.number,
                "title": ncr.title,
                "status": ncr.status,
                "complaint_ref": complaint_ref,
                "serials": len(serials),
            },
            ip,
        )
        if investigate:
            before = _move(ncr, "investigating")
            await _audit(
                s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip
            )
    return _info(ncr, {plant.id: plant.code}, len(serials))


async def list_ncrs(sessions: Sessions, actor: Actor, *, limit: int) -> list[NcrInfo]:
    """Newest first, in the plants where `actor` may view NCRs (require_any(*VIEW_NCRS))."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncrs = await repository.newest(s, list(actor.plant_ids), limit)
        codes = {p.id: p.code for p in await tenancy.plants(s, list(actor.plant_ids))}
        counts = await repository.item_counts(s, [n.id for n in ncrs])
    return [_info(n, codes, counts.get(n.id, 0)) for n in ncrs]


async def _load(s: AsyncSession, actor: Actor, ncr_id: uuid.UUID, *, lock: bool = False) -> Ncr:
    """404, never 403, for an NCR outside the actor's plants: don't confirm it exists."""
    ncr = await repository.get(s, ncr_id, lock=lock)  # RLS already hides other tenants/plants
    if ncr is None or ncr.plant_id not in actor.plant_ids:
        raise NOT_FOUND
    return ncr


async def get_ncr(sessions: Sessions, actor: Actor, ncr_id: uuid.UUID) -> NcrInfo:
    return (await get_detail(sessions, actor, ncr_id)).ncr


async def get_detail(sessions: Sessions, actor: Actor, ncr_id: uuid.UUID) -> NcrDetail:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id)
        (plant,) = await tenancy.plants(s, [ncr.plant_id])
        serials = await repository.items(s, ncr.id)
        tasks = await repository.tasks(s, ncr.id)
        people = [t.done_by for t in tasks if t.done_by] + (
            [ncr.contained_by] if ncr.contained_by else []
        )
        labels = await user_labels(s, people)
    return NcrDetail(
        ncr=_info(ncr, {plant.id: plant.code}, len(serials)),
        description=ncr.description,
        serials=serials,
        containment=ncr.containment,
        contained_by=labels.get(ncr.contained_by) if ncr.contained_by else None,
        tasks=[_task(t, labels) for t in tasks],
    )


async def trace(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, pick: str | None = None
) -> investigation.Trace:
    """The live trace of the NCR's serials (the suggestion, or the `pick` candidate)."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id)
        serials = await repository.items(s, ncr.id)
        return await investigation.trace(s, ncr.plant_id, serials, ncr.defect_code, pick)


def _plan_tasks(ncr: Ncr, rng: investigation.Range) -> list[tuple[str, str, str, int]]:
    """(kind, location, title, parts): sort every stock location, tell the customer about
    parts already shipped. Scrapped parts need nothing."""
    part = ncr.part_no or "parts"
    stock = sorted(
        ((loc, n) for loc, n in rng.locations.items() if loc not in ("SCRAP", "CUST")),
        key=lambda x: -x[1],
    )
    plan = [
        (
            "sort",
            loc,
            f"Sort {part} in {loc}"
            if loc != "unknown"
            else f"Find {part} with no recorded location",
            n,
        )
        for loc, n in stock
    ]
    if rng.locations.get("CUST"):
        who = ncr.customer or "the customer"
        plan.append(
            ("customer", "CUST", f"Ask {who} to hold the suspect {part}", rng.locations["CUST"])
        )
    return plan


async def confirm_containment(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, *, pick: str | None, ip: str | None
) -> NcrDetail:
    """D3: freeze the chosen suspect range on the NCR, create the containment tasks and move
    it to contained. `actor` comes from require(Action.BLOCK_STOCK)."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        if ncr.status != "investigating":
            _move(ncr, "contained")  # raises the 409 with the current status
        serials = await repository.items(s, ncr.id)
        tr = await investigation.trace(s, ncr.plant_id, serials, ncr.defect_code, pick)
        rng = tr.suggested
        if rng is None or (pick and rng.candidate.id != pick):
            raise AppError(
                409, "no_range", "No run holds every affected part, so there's no range to block."
            )
        now = datetime.now(UTC)
        ncr.containment = investigation.to_json(rng)
        ncr.contained_by, ncr.contained_at = actor.user_id, now
        plan = _plan_tasks(ncr, rng)
        await repository.add_all(
            s,
            [
                ContainmentTask(
                    tenant_id=actor.tenant_id,
                    plant_id=ncr.plant_id,
                    ncr_id=ncr.id,
                    position=i,
                    kind=kind,
                    location=loc,
                    title=title,
                    parts=n,
                )
                for i, (kind, loc, title, n) in enumerate(plan)
            ],
        )
        before = _move(ncr, "contained")
        c = rng.candidate
        await _audit(
            s,
            actor,
            ncr,
            "ncr.range_confirmed",
            {
                "basis": c.id,
                "label": c.label,
                "first_serial": c.first_serial,
                "last_serial": c.last_serial,
                "parts": rng.parts,
                "locations": rng.locations,
                "tasks": len(plan),
            },
            ip,
        )
        await _audit(s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip)
    return await get_detail(sessions, actor, ncr_id)


async def floor_tasks(sessions: Sessions, actor: Actor, *, limit: int = 50) -> list[FloorTask]:
    """Sorting tasks in the actor's plants (require_any(*TICK_CONTAINMENT)), open first."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        rows = await repository.floor_tasks(s, list(actor.plant_ids), limit)
        labels = await user_labels(s, [t.done_by for t, _ in rows if t.done_by])
    out = []
    for t, n in rows:
        c = (n.containment or {}).get("candidate", {})
        out.append(
            FloorTask(
                _task(t, labels),
                n.number,
                n.title,
                n.part_no,
                c.get("first_serial"),
                c.get("last_serial"),
            )
        )
    return out


async def tick_task(
    sessions: Sessions, actor: Actor, task_id: uuid.UUID, *, note: str | None, ip: str | None
) -> TaskInfo:
    """Mark a containment task done. `actor` comes from require_any(*TICK_CONTAINMENT)."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        task = await repository.get_task(s, task_id)
        if task is None or task.plant_id not in actor.plant_ids:
            raise TASK_NOT_FOUND
        if task.status == "done":
            raise AppError(409, "task_done", "That task is already done.")
        task.status, task.done_by, task.done_at, task.note = (
            "done",
            actor.user_id,
            datetime.now(UTC),
            note,
        )
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=task.plant_id,
            action="containment.task_done",
            entity_type="ncr",
            entity_id=task.ncr_id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"task_id": str(task.id), "title": task.title, "parts": task.parts, "note": note},
            ip=ip,
        )
        labels = await user_labels(s, [actor.user_id])
    return _task(task, labels)
