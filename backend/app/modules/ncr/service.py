"""Public interface of the ncr module; the only thing other modules may import.

Raise an NCR (number per plant and year), trace it, confirm the suspect range (D3) and tick the
containment tasks. Status moves only through TRANSITIONS:

    draft -> investigating -> contained -> drafting -> in_review -> approved -> closed
                                                  ^-- returned --'

contained = Find cause, drafting = Write 8D, in_review = Approve, approved = Act and close.
"""

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.core.permissions import Action, allows, parse_roles
from app.modules.ai_gateway import service as ai
from app.modules.audit import service as audit
from app.modules.capa import service as capa
from app.modules.eightd import service as eightd
from app.modules.identity.service import Actor, context_of, user_labels
from app.modules.investigation import service as investigation
from app.modules.ncr import intake, repository
from app.modules.ncr.models import ContainmentTask, Ncr, NcrItem
from app.modules.tenancy import service as tenancy

NOT_FOUND = AppError(404, "ncr_not_found", "That NCR doesn't exist or isn't in your plants.")
TASK_NOT_FOUND = AppError(404, "task_not_found", "That task doesn't exist or isn't in your plants.")

TRANSITIONS: frozenset[tuple[str, str]] = frozenset(
    {
        ("draft", "investigating"),
        ("investigating", "contained"),
        ("contained", "drafting"),
        ("drafting", "in_review"),
        ("in_review", "drafting"),
        ("in_review", "approved"),
        ("approved", "closed"),
    }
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
    submitted_by: uuid.UUID | None = None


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
    findings: dict[str, Any] | None = None
    report: dict[str, Any] | None = None
    actions: list[capa.ActionInfo] = field(default_factory=list)
    people: dict[str, str | None] = field(default_factory=dict)  # submitted_by, approved_by, …
    review_note: str | None = None
    submitted_at: datetime | None = None
    approved_at: datetime | None = None
    closed_at: datetime | None = None
    ai_available: bool = False
    approvers: list[str] = field(default_factory=list)  # who can approve, never the sender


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
        ncr.submitted_by,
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


async def read_complaint(
    sessions: Sessions, actor: Actor, *, plant_id: uuid.UUID, text: str
) -> dict[str, Any]:
    """Raise NCR step 1: the pasted complaint read into fields for the person to check."""
    actor.check_plant(plant_id)
    text = text.strip()[: intake.MAX_TEXT]
    if len(text) < 20:
        raise AppError(422, "too_short", "Paste the complaint text: the email or message body.")
    answer = await ai.structured(
        sessions,
        context_of(actor.session),
        plant_id=plant_id,
        user_id=actor.user_id,
        entity_id=None,
        purpose="ncr.read_complaint",
        system=intake.SYSTEM,
        prompt=f"<complaint>\n{text}\n</complaint>",
        schema=intake.SCHEMA,
        fast=True,
        fake=lambda: intake.fake(text),
        max_tokens=4000,
    )
    return intake.keep_quoted(answer.data, text) | {"model": answer.model}


async def _placed(
    s: AsyncSession, plant_id: uuid.UUID, serials: list[str], part_no: str | None, *, strict: bool
) -> tuple[str | None, str | None]:
    """(line, part_no) the serials point to. `strict` (the NCR is or will be investigating) needs
    every serial known and all from one line."""
    if not serials:
        return None, part_no
    check = await investigation.check_serials(s, plant_id, serials)
    if strict and check.unknown:
        raise _unknown_error(check.unknown)
    if strict and len(check.lines) > 1:
        raise AppError(
            422,
            "several_lines",
            f"These serials come from lines {', '.join(check.lines)}. Raise one NCR per line.",
        )
    line = check.lines[0] if len(check.lines) == 1 else None
    return line, part_no or (check.part_nos[0] if len(check.part_nos) == 1 else None)


def _items(ncr: Ncr, serials: list[str]) -> list[NcrItem]:
    return [
        NcrItem(
            tenant_id=ncr.tenant_id,
            plant_id=ncr.plant_id,
            ncr_id=ncr.id,
            position=i,
            serial_no=sn,
        )
        for i, sn in enumerate(serials)
    ]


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
        line, part_no = await _placed(s, plant_id, serials, part_no, strict=investigate)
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
            await repository.add_all(s, _items(ncr, serials))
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


async def update_ncr(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    *,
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
    """Finish a draft, or correct an NCR whose range isn't confirmed yet (a mistyped serial).
    After containment the facts are frozen: the range was computed from these serials."""
    serials = investigation.normalise(serials or [])[:MAX_SERIALS]
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "draft", "investigating", what="change the complaint and serials")
        strict = investigate or ncr.status == "investigating"
        if strict and not serials:
            raise AppError(
                422, "serials_required", "Add at least one affected serial to investigate."
            )
        line, part_no = await _placed(s, ncr.plant_id, serials, part_no, strict=strict)
        new = {
            "title": title,
            "customer": customer,
            "complaint_ref": complaint_ref,
            "part_no": part_no,
            "line": line,
            "defect_code": defect_code,
            "description": description,
        }
        changed = [k for k, v in new.items() if getattr(ncr, k) != v]
        for k in changed:
            setattr(ncr, k, new[k])
        before_serials = await repository.items(s, ncr.id)
        if before_serials != serials:
            await repository.clear_items(s, ncr.id)
            await repository.add_all(s, _items(ncr, serials))
            changed.append("serials")
        if changed:
            ncr.updated_at = datetime.now(UTC)
            await _audit(
                s,
                actor,
                ncr,
                "ncr.updated",
                {
                    "changed": changed,
                    "serials": len(serials),
                    "serials_added": [x for x in serials if x not in set(before_serials)],
                    "serials_removed": [x for x in before_serials if x not in set(serials)],
                },
                ip,
            )
        if ncr.status == "draft" and investigate:
            before = _move(ncr, "investigating")
            await _audit(
                s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip
            )
        (plant,) = await tenancy.plants(s, [ncr.plant_id])
        return _info(ncr, {plant.id: plant.code}, len(serials))


async def list_ncrs(sessions: Sessions, actor: Actor, *, limit: int) -> list[NcrInfo]:
    """Newest first, in the plants where `actor` may view NCRs (require_any(*VIEW_NCRS))."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncrs = await repository.newest(s, list(actor.plant_ids), limit)
        codes = {p.id: p.code for p in await tenancy.plants(s, list(actor.plant_ids))}
        counts = await repository.item_counts(s, [n.id for n in ncrs])
    return [_info(n, codes, counts.get(n.id, 0)) for n in ncrs]


@dataclass(frozen=True, slots=True)
class PulseInfo:
    """The plant numbers on the Quality Intelligence dashboard (all from NCR data)."""

    open: int
    raised_this_week: int
    raised_weekly: list[int]  # 8 weeks, oldest first; the last is the current 7 days
    not_contained: int  # NCRs still in draft or investigating
    parts_to_sort: int  # open sort tasks on NCRs that are not closed
    parts_to_sort_ncr: str | None  # the NCR holding the most of them
    median_days_to_close: float | None  # NCRs closed in the last 90 days
    closed_90d: int
    complaints_30d: int  # NCRs with a customer, raised in the last 30 days
    escaped_items_30d: int


async def pulse(sessions: Sessions, actor: Actor, *, now: datetime | None = None) -> PulseInfo:
    """Plant numbers across the plants where `actor` may view NCRs. Read-only."""
    now = now or datetime.now(UTC)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        raw = await repository.pulse_rows(s, list(actor.plant_ids), now)
    weekly = [0] * 8
    for created in raw.created:
        age = (now - created).days // 7
        if 0 <= age < 8:
            weekly[7 - age] += 1
    days = sorted((closed - created).total_seconds() / 86400 for created, closed in raw.closed)
    median = None
    if days:
        mid = len(days) // 2
        median = round(days[mid] if len(days) % 2 else (days[mid - 1] + days[mid]) / 2, 1)
    to_sort = raw.to_sort
    return PulseInfo(
        open=raw.open,
        raised_this_week=weekly[-1],
        raised_weekly=weekly,
        not_contained=raw.not_contained,
        parts_to_sort=sum(p for _, p in to_sort),
        parts_to_sort_ncr=to_sort[0][0] if to_sort else None,
        median_days_to_close=median,
        closed_90d=len(days),
        complaints_30d=raw.complaints_30d,
        escaped_items_30d=raw.escaped_items_30d,
    )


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
        actions = await capa.for_ncr(s, ncr.id)
        roles = {
            "submitted_by": ncr.submitted_by,
            "approved_by": ncr.approved_by,
            "closed_by": ncr.closed_by,
        }
        people = (
            [t.done_by for t in tasks if t.done_by]
            + ([ncr.contained_by] if ncr.contained_by else [])
            + [u for u in roles.values() if u]
            + [a.done_by for a in actions if a.done_by]
        )
        labels = await user_labels(s, people)
        approvers = await _approvers(s, ncr.plant_id, exclude=ncr.submitted_by or actor.user_id)
    return NcrDetail(
        ncr=_info(ncr, {plant.id: plant.code}, len(serials)),
        description=ncr.description,
        serials=serials,
        containment=ncr.containment,
        contained_by=labels.get(ncr.contained_by) if ncr.contained_by else None,
        tasks=[_task(t, labels) for t in tasks],
        findings=ncr.findings,
        report=ncr.report,
        actions=actions,
        people={k: labels.get(v) if v else None for k, v in roles.items()}
        | {str(a.id): labels.get(a.done_by) for a in actions if a.done_by}
        | {"submitted_by_id": str(ncr.submitted_by) if ncr.submitted_by else None},
        review_note=ncr.review_note,
        submitted_at=ncr.submitted_at,
        approved_at=ncr.approved_at,
        closed_at=ncr.closed_at,
        ai_available=ai.available(),
        approvers=approvers,
    )


@dataclass(frozen=True, slots=True)
class HistoryItem:
    at: datetime
    who: str | None
    action: str
    data: dict[str, Any]


async def history(sessions: Sessions, actor: Actor, ncr_id: uuid.UUID) -> list[HistoryItem]:
    """Everything recorded on this NCR, newest first. Same plant check as the NCR itself."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id)
        events = await audit.for_entity(s, "ncr", ncr.id)
        labels = await user_labels(s, [e.actor_id for e in events if e.actor_id])
    return [
        HistoryItem(e.at, labels.get(e.actor_id) if e.actor_id else None, e.action, e.data)
        for e in events
    ]


async def _approvers(s: AsyncSession, plant_id: uuid.UUID, *, exclude: uuid.UUID) -> list[str]:
    """Labels of the people in this plant who may approve an 8D, minus the sender."""
    members = await tenancy.members(s, [plant_id])
    ids = [
        u
        for u, plants in members.items()
        if u != exclude and allows(parse_roles(plants.get(plant_id, [])), Action.APPROVE_8D)
    ]
    labels = await user_labels(s, ids)
    return sorted(labels.values())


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


async def check_range(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, manual: investigation.ManualRange
) -> investigation.Range:
    """Preview a range set by hand: the same numbers the suggestion shows. Read-only."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id)
        _need(ncr, "investigating", what="set the range")
        serials = await repository.items(s, ncr.id)
        return await investigation.manual_range(s, ncr.plant_id, serials, ncr.defect_code, manual)


async def confirm_containment(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    *,
    pick: str | None,
    ip: str | None,
    manual: investigation.ManualRange | None = None,
) -> NcrDetail:
    """D3: freeze the chosen suspect range on the NCR, create the containment tasks and move
    it to contained. `actor` comes from require(Action.BLOCK_STOCK)."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        if ncr.status != "investigating":
            _move(ncr, "contained")  # raises the 409 with the current status
        serials = await repository.items(s, ncr.id)
        rng: investigation.Range | None
        if manual:
            if len(manual.reason.strip()) < 5:
                raise AppError(422, "reason_needed", "Say why you chose this range.")
            rng = await investigation.manual_range(
                s, ncr.plant_id, serials, ncr.defect_code, manual
            )
        else:
            tr = await investigation.trace(s, ncr.plant_id, serials, ncr.defect_code, pick)
            rng = tr.suggested
            if rng is None or (pick and rng.candidate.id != pick):
                raise AppError(
                    409,
                    "no_range",
                    "No run holds every affected part. Set the range by hand instead.",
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
                "reason": manual.reason.strip() if manual else None,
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
        info = _task(task, labels)
        # D3 states how many tasks are done, so it follows each tick until the NCR is closed.
        ncr = await _load(s, actor, task.ncr_id, lock=True)
        await _sync_d3(s, ncr)
    return info


async def _sync_d3(s: AsyncSession, ncr: Ncr) -> None:
    """Rebuild D3 from the frozen range and today's tasks, unless a person rewrote it."""
    d3 = (ncr.report or {}).get("D3") or {}
    if ncr.status == "closed" or d3.get("source") != "code":
        return
    tasks = await repository.tasks(s, ncr.id)
    text = eightd.d3_text(
        {
            "title": ncr.title,
            "containment": ncr.containment,
            "tasks": [{"title": t.title, "status": t.status} for t in tasks],
        }
    )
    ncr.report = {**(ncr.report or {}), "D3": {**d3, "text": text}}


# ---- Slice 3 · Find cause --------------------------------------------------------------------


def _need(ncr: Ncr, *statuses: str, what: str) -> None:
    if ncr.status not in statuses:
        raise AppError(
            409,
            "wrong_step",
            f"You can only {what} while the NCR is {' or '.join(statuses)}.",
            {"status": ncr.status},
        )


async def find_causes(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, *, ip: str | None
) -> NcrDetail:
    """Rank the factors (code only) and freeze them on the NCR. Re-running replaces them and
    drops earlier confirm/dismiss decisions; both are audited. Causes added by hand stay."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "contained", what="find causes")
        if not ncr.containment or not ncr.line:
            raise AppError(409, "no_range", "Confirm the suspect range first.")
        serials = await repository.items(s, ncr.id)
        found = await investigation.find_causes(
            s, ncr.plant_id, ncr.line, serials, ncr.defect_code, ncr.containment
        )
        by_hand = [f for f in (ncr.findings or {}).get("factors", []) if f["kind"] == "person"]
        ranked = len(found["factors"])
        found["factors"] += [{**f, "id": f"F{i}"} for i, f in enumerate(by_hand, start=ranked + 1)]
        found["computed_at"] = datetime.now(UTC).isoformat()
        ncr.findings = found
        ncr.updated_at = datetime.now(UTC)
        await _audit(
            s,
            actor,
            ncr,
            "ncr.causes_ranked",
            {
                "top": [f["key"] for f in found["factors"][:3]],
                "ruled_out": [r["key"] for r in found["ruled_out"]],
                "counts": found["counts"],
            },
            ip,
        )
    return await get_detail(sessions, actor, ncr_id)


async def decide_factor(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    factor_id: str,
    *,
    decision: str,
    note: str | None,
    ip: str | None,
) -> NcrDetail:
    """The QE confirms or dismisses one ranked factor (None clears it)."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "contained", what="confirm causes")
        findings = dict(ncr.findings or {})
        factors = [dict(f) for f in findings.get("factors", [])]
        hit = next((f for f in factors if f["id"] == factor_id), None)
        if hit is None:
            raise AppError(404, "factor_not_found", "That factor isn't in this NCR's findings.")
        hit["decision"], hit["note"] = (decision or None), note
        findings["factors"] = factors
        ncr.findings = findings
        await _audit(
            s,
            actor,
            ncr,
            "ncr.factor_decided",
            {"factor": hit["key"], "decision": decision, "note": note},
            ip,
        )
    return await get_detail(sessions, actor, ncr_id)


async def add_cause(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    *,
    group: str,
    label: str,
    why: str,
    ip: str | None,
) -> NcrDetail:
    """A cause the plant data can't show. The data is compared first, so the engineer sees what
    it does say; the cause is marked as a person's everywhere, with no score or plant rows."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "contained", what="add causes")
        if not ncr.findings:
            raise AppError(409, "not_ranked", "Rank the causes first.")
        factors = list(ncr.findings.get("factors", []))
        n = len(factors) + 1
        factors.append(
            {
                "id": f"F{n}",
                "key": f"person:{uuid.uuid4().hex[:8]}",
                "kind": "person",
                "group": group,
                "label": label,
                "station": None,
                "score": 0.0,
                "why": why,
                "stats": {},
                "evidence": [],
                "decision": "confirmed",
            }
        )
        ncr.findings = {**ncr.findings, "factors": factors}
        ncr.updated_at = datetime.now(UTC)
        await _audit(
            s, actor, ncr, "ncr.cause_added", {"group": group, "label": label, "why": why}, ip
        )
    return await get_detail(sessions, actor, ncr_id)


async def confirm_causes(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, *, ip: str | None
) -> NcrDetail:
    """Find cause → Write 8D. Needs at least one confirmed factor and none left undecided.
    D3 is filled from the frozen containment (code, not AI)."""
    detail = await get_detail(sessions, actor, ncr_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "contained", what="confirm causes")
        factors = (ncr.findings or {}).get("factors", [])
        if not any(f.get("decision") == "confirmed" for f in factors):
            raise AppError(409, "no_cause", "Confirm at least one cause before writing the 8D.")
        if any(not f.get("decision") for f in factors):
            raise AppError(409, "undecided", "Confirm or dismiss every ranked factor first.")
        report = dict(ncr.report or {})
        report.setdefault(
            "D3",
            {"source": "code", "text": eightd.d3_text(_facts_input(detail)), "accepted": True},
        )
        ncr.report = report
        before = _move(ncr, "drafting")
        await _audit(
            s,
            actor,
            ncr,
            "ncr.causes_confirmed",
            {"confirmed": [f["key"] for f in factors if f.get("decision") == "confirmed"]},
            ip,
        )
        await _audit(s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip)
    return await get_detail(sessions, actor, ncr_id)


# ---- Slice 4 · Write 8D (AI drafts D2 and D4; people write the rest) --------------------------


def _facts_input(d: NcrDetail) -> dict[str, Any]:
    return {
        "id": d.ncr.id,
        "plant_id": d.ncr.plant_id,
        "title": d.ncr.title,
        "customer": d.ncr.customer,
        "complaint_ref": d.ncr.complaint_ref,
        "part_no": d.ncr.part_no,
        "line": d.ncr.line,
        "defect_code": d.ncr.defect_code,
        "description": d.description,
        "serials": d.serials,
        "containment": d.containment,
        "tasks": [{"title": t.title, "status": t.status} for t in d.tasks],
    }


async def draft_section(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, section: str, *, ip: str | None
) -> NcrDetail:
    """AI draft of D2 or D4. The model runs outside any DB transaction; the result is stored
    as an unaccepted AI draft."""
    if section not in eightd.AI_SECTIONS:
        raise AppError(422, "not_ai", f"{section} is written by people.")
    detail = await get_detail(sessions, actor, ncr_id)
    if detail.ncr.status != "drafting":
        raise AppError(409, "wrong_step", "AI drafts are made while writing the 8D.")
    drafted = await eightd.draft(
        sessions,
        context_of(actor.session),
        section=section,
        ncr=_facts_input(detail),
        findings=detail.findings,
        user_id=actor.user_id,
    )
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "drafting", what="draft the 8D")
        ncr.report = {**(ncr.report or {}), section: drafted}
        await _audit(
            s,
            actor,
            ncr,
            "8d.ai_drafted",
            {
                "section": section,
                "model": drafted["model"],
                "sentences": len(drafted["sentences"]),
                "removed": len(drafted["removed"]),
            },
            ip,
        )
    return await get_detail(sessions, actor, ncr_id)


async def save_section(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    section: str,
    *,
    text: str | None,
    accept: bool,
    ip: str | None,
) -> NcrDetail:
    """A person writes a section, edits an AI draft, or accepts it as it is."""
    if section not in eightd.SECTIONS:
        raise AppError(422, "bad_section", "Sections are D1 to D8.")
    if section in eightd.FROM_ACTIONS:
        raise AppError(
            409,
            "from_actions",
            "D5 and D6 come from the actions list. Add or change actions there.",
        )
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "drafting", what="write the 8D")
        cur = dict((ncr.report or {}).get(section) or {})
        was_ai = cur.get("source") in ("ai", "ai_edited")
        if text is not None and text.strip() != (cur.get("text") or "").strip():
            cur["text"] = text.strip()
            cur["source"] = "ai_edited" if was_ai else "person"
        if not (cur.get("text") or "").strip():
            raise AppError(422, "empty", "Write something before saving.")
        cur["accepted"] = bool(accept or not was_ai)
        cur["by"] = str(actor.user_id)
        ncr.report = {**(ncr.report or {}), section: cur}
        await _audit(
            s,
            actor,
            ncr,
            "8d.section_saved",
            {
                "section": section,
                "source": cur.get("source"),
                "accepted": cur["accepted"],
                "model": cur.get("model"),
            },
            ip,
        )
    return await get_detail(sessions, actor, ncr_id)


async def submit(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, *, ip: str | None
) -> NcrDetail:
    """Write 8D → Approve: every section written, every AI draft accepted by a person."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "drafting", what="send the 8D for approval")
        report = ncr.report or {}
        missing = [k for k in eightd.SECTIONS if not (report.get(k) or {}).get("text")]
        if missing:
            raise AppError(
                409, "sections_missing", f"Write {', '.join(missing)} first.", {"missing": missing}
            )
        pending = [k for k, v in report.items() if not v.get("accepted")]
        if pending:
            raise AppError(
                409, "not_accepted", f"Accept or edit the AI draft in {', '.join(pending)}."
            )
        if not await _approvers(s, ncr.plant_id, exclude=actor.user_id):
            raise AppError(
                409,
                "no_approver",
                "No one else in this plant can approve 8Ds. Ask your plant admin to give a "
                "quality head access to this plant.",
            )
        ncr.submitted_by, ncr.submitted_at, ncr.review_note = actor.user_id, datetime.now(UTC), None
        before = _move(ncr, "in_review")
        await _audit(s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip)
    return await get_detail(sessions, actor, ncr_id)


# ---- Slice 5 · Approve, act and close ----------------------------------------------------------


async def review(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    *,
    approve: bool,
    note: str | None,
    ip: str | None,
) -> NcrDetail:
    """Quality head approves, or returns with a reason. Whoever sent it can't approve it."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "in_review", what="review the 8D")
        if approve:
            if ncr.submitted_by == actor.user_id:
                raise AppError(
                    403, "self_approval", "You sent this 8D, so someone else approves it."
                )
            ncr.approved_by, ncr.approved_at = actor.user_id, datetime.now(UTC)
            before = _move(ncr, "approved")
        else:
            if not (note or "").strip():
                raise AppError(422, "note_needed", "Say what needs changing.")
            ncr.review_note = note
            before = _move(ncr, "drafting")
            # Reopened sections need a fresh accept? No: the author edits what was asked.
        await _audit(s, actor, ncr, "ncr.reviewed", {"approved": approve, "note": note}, ip)
        await _audit(s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip)
    return await get_detail(sessions, actor, ncr_id)


async def add_action(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    *,
    kind: str,
    title: str,
    owner: str,
    due_on: Any,
    check: str | None = None,
    ip: str | None,
) -> NcrDetail:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "drafting", "approved", what="plan actions")
        a = await capa.add(
            s,
            tenant_id=actor.tenant_id,
            plant_id=ncr.plant_id,
            ncr_id=ncr.id,
            kind=kind,
            title=title,
            owner=owner,
            due_on=due_on,
            check=check,
            created_by=actor.user_id,
        )
        await _sync_actions(s, ncr)
        await _audit(
            s,
            actor,
            ncr,
            "capa.action_added",
            {
                "action_id": str(a.id),
                "kind": kind,
                "title": title,
                "owner": owner,
                "due_on": str(due_on),
                "check": check,
            },
            ip,
        )
    return await get_detail(sessions, actor, ncr_id)


async def _sync_actions(s: AsyncSession, ncr: Ncr) -> None:
    """While the 8D is being written, D5 and D6 mirror the actions list."""
    if ncr.status != "drafting":
        return
    sections = eightd.action_sections(await capa.for_ncr(s, ncr.id))
    ncr.report = {**(ncr.report or {}), **sections}


async def remove_action(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, action_id: uuid.UUID, *, ip: str | None
) -> NcrDetail:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "drafting", what="change the actions")
        await capa.remove(s, action_id, ncr_id=ncr.id, plant_ids=(ncr.plant_id,))
        await _sync_actions(s, ncr)
        await _audit(s, actor, ncr, "capa.action_removed", {"action_id": str(action_id)}, ip)
    return await get_detail(sessions, actor, ncr_id)


async def finish_action(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    action_id: uuid.UUID,
    *,
    evidence: str,
    ip: str | None,
) -> NcrDetail:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id)
        _need(ncr, "approved", what="finish actions")
        a = await capa.mark_done(
            s, action_id, plant_ids=(ncr.plant_id,), by=actor.user_id, evidence=evidence
        )
        if a.ncr_id != ncr.id:
            raise capa.NOT_FOUND
        await _audit(
            s,
            actor,
            ncr,
            "capa.action_done",
            {"action_id": str(a.id), "title": a.title, "evidence": evidence},
            ip,
        )
    return await get_detail(sessions, actor, ncr_id)


async def close(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, *, ip: str | None
) -> NcrDetail:
    """Quality head closes once every action and every containment task is done."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await _load(s, actor, ncr_id, lock=True)
        _need(ncr, "approved", what="close the NCR")
        actions = await capa.for_ncr(s, ncr.id)
        if not actions:
            raise AppError(409, "no_actions", "Add at least one corrective action before closing.")
        open_ = [a.title for a in actions if a.status != "done"]
        if open_:
            raise AppError(409, "actions_open", f"{len(open_)} action(s) still open.")
        unsorted = [t for t in await repository.tasks(s, ncr.id) if t.status != "done"]
        if unsorted:
            raise AppError(
                409,
                "containment_open",
                f"{len(unsorted)} containment task(s) still open. Suspect parts must be sorted "
                "before the NCR closes.",
            )
        ncr.closed_by, ncr.closed_at = actor.user_id, datetime.now(UTC)
        before = _move(ncr, "closed")
        await _audit(s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip)
    return await get_detail(sessions, actor, ncr_id)
