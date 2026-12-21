"""Public interface of the ncr module; the only thing other modules may import.

Raise an NCR (number per plant and year), trace it, confirm the suspect range (D3) and tick the
containment tasks. Status moves only through TRANSITIONS:

    draft -> investigating -> contained -> drafting -> in_review -> approved -> closed
                                                  ^-- returned --'

contained = Find cause, drafting = Write 8D, in_review = Approve, approved = Act and close.
"""

import uuid
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from typing import Any
from zoneinfo import ZoneInfo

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
from app.modules.masterdata import service as masterdata
from app.modules.mesdata import service as mes
from app.modules.ncr import by_hand as typed
from app.modules.ncr import intake, repository
from app.modules.ncr.by_hand import Listed, Unit
from app.modules.ncr.models import ContainmentTask, Ncr, NcrItem
from app.modules.notifications import service as notifications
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
    time_zone: str
    customer: str | None
    complaint_ref: str | None
    part_no: str | None
    line: str | None
    defect_code: str | None
    defect_name: str | None  # what the plant calls it; None until someone names the code
    returned: int
    created_by: uuid.UUID
    created_at: datetime
    contained_at: datetime | None
    submitted_by: uuid.UUID | None = None
    due_on: date | None = None  # when the customer wants the 8D
    late: bool = False
    supplier_code: str | None = None  # the supplier a person marked as the cause


@dataclass(frozen=True, slots=True)
class LateItem:
    """A late 8D (`action_id` None) or a late action."""

    ncr_id: uuid.UUID
    plant_id: uuid.UUID
    number: str
    ncr_title: str
    title: str
    due_on: date
    days_late: int
    action_id: uuid.UUID | None = None
    owner: str | None = None
    owner_email: str | None = None
    reminded_at: datetime | None = None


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
class PhotoInfo:
    id: uuid.UUID
    section: str
    caption: str
    width: int
    height: int


@dataclass(frozen=True, slots=True)
class NcrDetail:
    ncr: NcrInfo
    description: str | None
    serials: list[str]
    containment: dict[str, Any] | None
    contained_by: str | None
    by_hand: bool = False  # the numbers are typed; the plant data doesn't hold them
    unit_kind: str = "serial"
    units: list[Unit] = field(default_factory=list)
    changes: list[mes.ChangeInfo] = field(default_factory=list)
    entered_by: dict[str, str] = field(default_factory=dict)  # 8D section -> who typed its facts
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
    photos: list[PhotoInfo] = field(default_factory=list)
    plant_name: str = ""


@dataclass(frozen=True, slots=True)
class FloorTask:
    task: TaskInfo
    time_zone: str
    ncr_number: str
    ncr_title: str
    part_no: str | None
    first_serial: str | None
    last_serial: str | None
    numbers: list[str] = field(default_factory=list)  # the exact lots or serials, listed by hand


Codes = dict[uuid.UUID, masterdata.Defects]  # by plant


def plant_today(time_zone: str, now: datetime | None = None) -> date:
    """The date on the plant's calendar. Due today isn't late yet; due yesterday is."""
    return (now or datetime.now(UTC)).astimezone(ZoneInfo(time_zone)).date()


def _info(
    ncr: Ncr, plants: dict[uuid.UUID, tenancy.PlantInfo], codes: Codes, returned: int
) -> NcrInfo:
    return NcrInfo(
        ncr.id,
        ncr.number,
        ncr.title,
        ncr.status,
        ncr.plant_id,
        plants[ncr.plant_id].code,
        plants[ncr.plant_id].time_zone,
        ncr.customer,
        ncr.complaint_ref,
        ncr.part_no,
        mes.named_line(ncr.line),
        ncr.defect_code,
        codes[ncr.plant_id].name(ncr.defect_code) if ncr.plant_id in codes else None,
        returned,
        ncr.created_by,
        ncr.created_at,
        ncr.contained_at,
        ncr.submitted_by,
        ncr.due_on,
        ncr.due_on is not None
        and ncr.status not in ("approved", "closed")
        and ncr.due_on < plant_today(plants[ncr.plant_id].time_zone),
        ncr.supplier_code,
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


async def audit_ncr(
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
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        names = (await masterdata.defects(s, plant_id)).names
        mask = eightd.Mask(None, await masterdata.staff_ids(s, plant_id))
    masked = mask(text)
    answer = await ai.structured(
        sessions,
        context_of(actor.session),
        plant_id=plant_id,
        user_id=actor.user_id,
        entity_id=None,
        purpose="ncr.read_complaint",
        system=intake.system(names),
        prompt=f"<complaint>\n{masked}\n</complaint>",
        schema=intake.schema(names),
        fast=True,
        fake=lambda: intake.fake(masked, names),
        max_tokens=4000,
    )
    return intake.keep_quoted(mask.undo_all(answer.data), text, names) | {"model": answer.model}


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


async def _not_in_data(
    s: AsyncSession, plant_id: uuid.UUID, unit_kind: str, units: list[Unit]
) -> None:
    """Typed numbers the plant data does hold have to be traced: a typed list would hide what the
    data knows."""
    if not units:
        return
    check = await investigation.check_serials(s, plant_id, [u.number for u in units])
    if not check.unknown:
        raise AppError(
            409,
            "in_plant_data",
            f"These {unit_kind}s are in the plant data now. Use the data instead "
            "of typing the parts.",
        )


async def _units(
    s: AsyncSession,
    plant_id: uuid.UUID,
    part_no: str | None,
    *,
    by_hand: bool,
    unit_kind: str,
    serials: list[str],
    lots: list[tuple[str, int | None]],
    strict: bool,
) -> tuple[list[Unit], str, str | None, str | None]:
    """(units, unit kind, line, part_no) from the form. `strict`: the NCR is or will be
    investigating. For numbers in the plant data, the data says whether they are lots."""
    if not by_hand:
        pieces = {n.strip().upper(): p for n, p in lots}
        numbers = investigation.normalise([*serials, *pieces])[:MAX_SERIALS]
        unit_kind = (await investigation.check_serials(s, plant_id, numbers)).unit_kind
        units = [Unit(x, pieces.get(x) if unit_kind == "lot" else None) for x in numbers]
    else:
        units = typed.returned_units(unit_kind, serials, lots, MAX_SERIALS)
    if strict and not units:
        raise AppError(
            422, "serials_required", f"Add at least one affected {unit_kind} to investigate."
        )
    if not by_hand:
        line, part_no = await _placed(
            s, plant_id, [u.number for u in units], part_no, strict=strict
        )
        return units, unit_kind, line, part_no
    if strict:
        uncounted = [u.number for u in units if unit_kind == "lot" and not u.pieces]
        if uncounted:
            raise AppError(
                422, "pieces_needed", f"Say how many pieces came back from {uncounted[0]}."
            )
        await _not_in_data(s, plant_id, unit_kind, units)
    return units, unit_kind, None, part_no


def _items(ncr: Ncr, units: list[Unit], by_hand: bool, unit_kind: str) -> list[NcrItem]:
    return [
        NcrItem(
            tenant_id=ncr.tenant_id,
            plant_id=ncr.plant_id,
            ncr_id=ncr.id,
            position=i,
            serial_no=u.number,
            qty_affected=u.pieces,
            unit_kind=unit_kind,
            by_hand=by_hand,
        )
        for i, u in enumerate(units)
    ]


def _pieces(units: list[Unit]) -> int:
    return sum(u.pieces or 1 for u in units)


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
    by_hand: bool = False,
    unit_kind: str = "serial",
    lots: list[tuple[str, int | None]] | None = None,
    due_on: date | None = None,
) -> NcrInfo:
    """Create an NCR; with `investigate` it starts investigating at once, which needs at
    least one serial and every serial known, or typed lots or serials (`by_hand`).
    `actor` comes from require(Action.RAISE_NCR)."""
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        units, unit_kind, line, part_no = await _units(
            s,
            plant_id,
            part_no,
            by_hand=by_hand,
            unit_kind=unit_kind,
            serials=serials or [],
            lots=lots or [],
            strict=investigate,
        )
        (plant,) = await tenancy.plants(s, [plant_id])
        codes = await masterdata.defects_by_plant(s, [plant_id])
        year = datetime.now(ZoneInfo(plant.time_zone)).year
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
                due_on=due_on,
                created_by=actor.user_id,
            ),
        )
        if units:
            await repository.add_all(s, _items(ncr, units, by_hand, unit_kind))
        await audit_ncr(
            s,
            actor,
            ncr,
            "ncr.created",
            {
                "number": ncr.number,
                "title": ncr.title,
                "status": ncr.status,
                "complaint_ref": complaint_ref,
                "serials": len(units),
                "by_hand": by_hand,
                "unit_kind": unit_kind,
            },
            ip,
        )
        if investigate:
            before = _move(ncr, "investigating")
            await audit_ncr(
                s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip
            )
    return _info(ncr, {plant.id: plant}, codes, _pieces(units))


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
    by_hand: bool = False,
    unit_kind: str = "serial",
    lots: list[tuple[str, int | None]] | None = None,
    due_on: date | None = None,
) -> NcrInfo:
    """Finish a draft, or correct an NCR whose range isn't confirmed yet (a mistyped serial).
    After containment the facts are frozen: the range was computed from these serials."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "draft", "investigating", what="change the complaint and serials")
        strict = investigate or ncr.status == "investigating"
        units, unit_kind, line, part_no = await _units(
            s,
            ncr.plant_id,
            part_no,
            by_hand=by_hand,
            unit_kind=unit_kind,
            serials=serials or [],
            lots=lots or [],
            strict=strict,
        )
        new = {
            "title": title,
            "customer": customer,
            "complaint_ref": complaint_ref,
            "part_no": part_no,
            "line": line,
            "defect_code": defect_code,
            "description": description,
            "due_on": due_on,
        }
        changed = [k for k, v in new.items() if getattr(ncr, k) != v]
        for k in changed:
            setattr(ncr, k, new[k])
        before_items = await repository.units(s, ncr.id)
        before_serials = [x.serial_no for x in before_items]
        now_serials = [u.number for u in units]
        was = [(x.serial_no, x.qty_affected, x.unit_kind, x.by_hand) for x in before_items]
        if was != [(u.number, u.pieces, unit_kind, by_hand) for u in units]:
            await repository.clear_items(s, ncr.id)
            await repository.add_all(s, _items(ncr, units, by_hand, unit_kind))
            changed.append("lots" if unit_kind == "lot" else "serials")
        if changed:
            ncr.updated_at = datetime.now(UTC)
            await audit_ncr(
                s,
                actor,
                ncr,
                "ncr.updated",
                {
                    "changed": changed,
                    "serials": len(units),
                    "by_hand": by_hand,
                    "serials_added": [x for x in now_serials if x not in set(before_serials)],
                    "serials_removed": [x for x in before_serials if x not in set(now_serials)],
                },
                ip,
            )
        if ncr.status == "draft" and investigate:
            before = _move(ncr, "investigating")
            await audit_ncr(
                s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip
            )
        (plant,) = await tenancy.plants(s, [ncr.plant_id])
        codes = await masterdata.defects_by_plant(s, [ncr.plant_id])
        return _info(ncr, {plant.id: plant}, codes, _pieces(units))


async def list_ncrs(sessions: Sessions, actor: Actor, *, limit: int) -> list[NcrInfo]:
    """Newest first, in the plants where `actor` may view NCRs (require_any(*VIEW_NCRS))."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncrs = await repository.newest(s, list(actor.plant_ids), limit)
        plants = {p.id: p for p in await tenancy.plants(s, list(actor.plant_ids))}
        codes = await masterdata.defects_by_plant(s, list(actor.plant_ids))
        counts = await repository.item_counts(s, [n.id for n in ncrs])
    return [_info(n, plants, codes, counts.get(n.id, 0)) for n in ncrs]


async def find_late(
    s: AsyncSession, plant_ids: list[uuid.UUID], *, now: datetime | None = None
) -> list[LateItem]:
    """Late 8Ds and late actions in these plants, most days late first."""
    out: list[LateItem] = []
    for plant in await tenancy.plants(s, plant_ids):
        today = plant_today(plant.time_zone, now)
        for n in await repository.late_8ds(s, plant.id, today):
            assert n.due_on is not None  # the query asked for a date in the past
            late = (today - n.due_on).days
            out.append(LateItem(n.id, plant.id, n.number, n.title, n.title, n.due_on, late))
        actions = await capa.late(s, plant.id, today)
        ncrs = {n.id: n for n in await repository.by_ids(s, [a.ncr_id for a in actions])}
        told = await notifications.last_sent(s, [a.id for a in actions])
        for a in actions:
            n = ncrs[a.ncr_id]
            out.append(
                LateItem(
                    n.id,
                    plant.id,
                    n.number,
                    n.title,
                    a.title,
                    a.due_on,
                    (today - a.due_on).days,
                    action_id=a.id,
                    owner=a.owner,
                    owner_email=a.owner_email,
                    reminded_at=told.get(a.id),
                )
            )
    return sorted(out, key=lambda x: (-x.days_late, x.number, x.title))


async def list_late(sessions: Sessions, actor: Actor) -> list[LateItem]:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        return await find_late(s, list(actor.plant_ids))


async def set_due(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, due_on: date | None, *, ip: str | None
) -> NcrDetail:
    """The customer moved the date (or gave one). Open until the NCR closes."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        if ncr.status == "closed":
            raise AppError(409, "wrong_step", "This NCR is closed.")
        before = ncr.due_on
        if before != due_on:
            ncr.due_on = due_on
            said = {"from": str(before) if before else None, "to": str(due_on) if due_on else None}
            await audit_ncr(s, actor, ncr, "ncr.due_changed", said, ip)
    return await get_detail(sessions, actor, ncr_id)


SUPPLIER_LONGEST = 64


async def set_supplier(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, code: str | None, *, ip: str | None
) -> NcrDetail:
    """A person marks (or clears) the supplier that caused this NCR. Only people do this; the
    app suggests suppliers from the lots in the NCR's parts (`supplier_hints`)."""
    code = (code or "").strip() or None
    if code and len(code) > SUPPLIER_LONGEST:
        raise AppError(422, "supplier_too_long", "A supplier code is at most 64 characters.")
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        if ncr.status == "closed":
            raise AppError(409, "wrong_step", "This NCR is closed.")
        before = ncr.supplier_code
        if before != code:
            ncr.supplier_code = code
            ncr.updated_at = datetime.now(UTC)
            await audit_ncr(s, actor, ncr, "ncr.supplier_changed", {"from": before, "to": code}, ip)
    return await get_detail(sessions, actor, ncr_id)


async def supplier_hints(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID
) -> list[mes.SupplierHint]:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id)
        return await mes.suppliers_in(s, ncr.plant_id, await repository.items(s, ncr.id))


@dataclass(frozen=True, slots=True)
class SupplierNcr:
    id: uuid.UUID
    number: str
    title: str
    status: str
    plant_id: uuid.UUID
    supplier_code: str
    created_at: datetime
    closed_at: datetime | None
    parts_reported: int  # pieces the customer or plant reported: a serial is one


async def supplier_ncrs(
    s: AsyncSession, plant_ids: list[uuid.UUID], since: datetime | None
) -> list[SupplierNcr]:
    """NCRs a person marked as caused by a supplier, raised since `since` (None: all). Call
    inside the caller's tenant transaction."""
    rows = await repository.with_supplier(s, plant_ids, since)
    counts = await repository.item_counts(s, [n.id for n in rows]) if rows else {}
    return [
        SupplierNcr(
            n.id, n.number, n.title, n.status, n.plant_id, n.supplier_code or "",
            n.created_at, n.closed_at, counts.get(n.id, 0),
        )
        for n in rows
    ]  # fmt: skip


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


async def load_ncr(s: AsyncSession, actor: Actor, ncr_id: uuid.UUID, *, lock: bool = False) -> Ncr:
    """404, never 403, for an NCR outside the actor's plants: don't confirm it exists."""
    ncr = await repository.get(s, ncr_id, lock=lock)  # RLS already hides other tenants/plants
    if ncr is None or ncr.plant_id not in actor.plant_ids:
        raise NOT_FOUND
    return ncr


async def _zone(s: AsyncSession, ncr: Ncr) -> str:
    (plant,) = await tenancy.plants(s, [ncr.plant_id])
    return plant.time_zone


async def get_ncr(sessions: Sessions, actor: Actor, ncr_id: uuid.UUID) -> NcrInfo:
    return (await get_detail(sessions, actor, ncr_id)).ncr


async def get_detail(sessions: Sessions, actor: Actor, ncr_id: uuid.UUID) -> NcrDetail:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id)
        (plant,) = await tenancy.plants(s, [ncr.plant_id])
        codes = await masterdata.defects_by_plant(s, [ncr.plant_id])
        items = await repository.units(s, ncr.id)
        units = [Unit(x.serial_no, x.qty_affected) for x in items]
        changes = await mes.entered_changes(s, ncr.id)
        tasks = await repository.tasks(s, ncr.id)
        actions = await capa.for_ncr(s, ncr.id)
        photos = await repository.photos(s, ncr.id)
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
    contained_by = labels.get(ncr.contained_by) if ncr.contained_by else None
    return NcrDetail(
        ncr=_info(ncr, {plant.id: plant}, codes, _pieces(units)),
        description=ncr.description,
        serials=[u.number for u in units],
        containment=ncr.containment,
        contained_by=contained_by,
        by_hand=any(x.by_hand for x in items),
        unit_kind=items[0].unit_kind if items else "serial",
        units=units,
        changes=changes,
        entered_by=eightd.entered_by(ncr.containment, contained_by, ncr.findings),
        tasks=[_task(t, labels) for t in tasks],
        findings=ncr.findings,
        report=eightd.readable(ncr.report),
        actions=actions,
        photos=[PhotoInfo(p.id, p.section, p.caption, p.width, p.height) for p in photos],
        plant_name=plant.name,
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


# ---- What the Quality agent may read (ADR-017) ------------------------------------------------


@dataclass(frozen=True, slots=True)
class NcrBrief:
    """One NCR in short. `causes`: what the engineer confirmed, as (group, label)."""

    ncr: NcrInfo
    causes: list[tuple[str, str]]
    actions: list[capa.ActionInfo]


@dataclass(frozen=True, slots=True)
class PlantQuality:
    total: int  # NCRs in this plant; `briefs` holds the newest ones
    briefs: list[NcrBrief]
    late: list[LateItem]
    holding: set[uuid.UUID]  # NCRs whose affected parts or lots include a number asked about
    to_sort: list[tuple[str, str, int]]  # open sorting tasks: NCR number, what to do, parts


BRIEFS = 500
SORT_TASKS = 20


async def plant_quality(
    sessions: Sessions, actor: Actor, plant_id: uuid.UUID, numbers: list[str]
) -> PlantQuality:
    """Everything the agent's answers start from, for one plant the actor may view NCRs in."""
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncrs = await repository.newest(s, [plant_id], BRIEFS)
        total = await repository.count_in(s, plant_id)
        plants = {p.id: p for p in await tenancy.plants(s, [plant_id])}
        codes = await masterdata.defects_by_plant(s, [plant_id])
        counts = await repository.item_counts(s, [n.id for n in ncrs])
        actions = await capa.for_ncrs(s, [n.id for n in ncrs])
        late = await find_late(s, [plant_id])
        holding = await repository.holding(s, plant_id, numbers)
        tasks = await repository.floor_tasks(s, [plant_id], SORT_TASKS)
    briefs = [
        NcrBrief(
            _info(n, plants, codes, counts.get(n.id, 0)),
            [
                (f["group"], f["label"])
                for f in (n.findings or {}).get("factors", [])
                if f.get("decision") == "confirmed"
            ],
            [a for a in actions if a.ncr_id == n.id],
        )
        for n in ncrs
    ]
    to_sort = [
        (n.number, t.title, t.parts)
        for t, n in tasks
        if t.status != "done" and n.status != "closed"
    ]
    return PlantQuality(total, briefs, late, holding, to_sort)


async def names(s: AsyncSession, plant_id: uuid.UUID) -> tuple[set[str], set[str]]:
    """Customers, and the people on this plant's NCRs and actions, so they can be hidden from
    an AI."""
    signed = await user_labels(s, await repository.people(s, plant_id))
    owners = await capa.owners(s, plant_id)
    return await repository.customers(s, plant_id), owners | set(signed.values())


def sheet(d: NcrDetail) -> dict[str, str]:
    """One NCR and its 8D as short texts with an id each, for an answer to name as its source."""
    zone = d.ncr.time_zone
    out = eightd.facts(_facts_input(d)) | eightd.finding_ids(d.findings, zone, confirmed_only=False)
    for f in (d.findings or {}).get("factors", []):
        if f["id"] in out:
            said = {"confirmed": "confirmed as a cause", "dismissed": "dismissed"}
            out[f["id"]] += f" Decision: {said.get(f.get('decision') or '', 'not decided yet')}."
    for key, section in sorted((d.report or {}).items()):
        if isinstance(section, dict) and (said_in := section.get("text")):
            state = "" if section.get("accepted", True) else " (AI draft, nobody has accepted it)"
            out[key] = f"8D section {key}{state}: {said_in}"
    for i, t in enumerate(d.tasks, start=1):
        done = f"done by {t.done_by}" if t.status == "done" and t.done_by else t.status
        out[f"T{i}"] = f"Containment task: {t.title}, {t.parts:,} parts, {done}."
    people = {"approved_by": "approved", "closed_by": "closed", "submitted_by": "sent for approval"}
    steps = [f"8D {said} by {who}" for k, said in people.items() if (who := d.people.get(k))]
    if d.review_note:
        steps.append(f"the approver returned it with the note: {d.review_note}")
    if steps:
        out["S1"] = "; ".join(steps) + "."
    return out


@dataclass(frozen=True, slots=True)
class HistoryItem:
    at: datetime
    who: str | None
    action: str
    data: dict[str, Any]


async def history(sessions: Sessions, actor: Actor, ncr_id: uuid.UUID) -> list[HistoryItem]:
    """Everything recorded on this NCR, newest first. Same plant check as the NCR itself."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id)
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
        ncr = await load_ncr(s, actor, ncr_id)
        serials = await repository.items(s, ncr.id)
        return await investigation.trace(
            s,
            ncr.plant_id,
            serials,
            ncr.defect_code,
            await _zone(s, ncr),
            pick,
            await _drift_start(s, ncr.id),
        )


async def _drift_start(s: AsyncSession, ncr_id: uuid.UUID) -> tuple[datetime, str] | None:
    """When the drift warning this NCR was raised from began. Imported here, not at the top:
    the drift module already imports this one."""
    from app.modules.drift import service as drift  # noqa: PLC0415

    return await drift.raised_as(s, ncr_id)


def _plan_tasks(
    ncr: Ncr, locations: dict[str, int], places: dict[str, str]
) -> list[tuple[str, str, str, int]]:
    """(kind, location, title, parts): sort every stock location, tell the customer about
    parts already shipped. Scrapped parts need nothing."""
    part = ncr.part_no or "parts"
    stock = sorted(
        ((loc, n) for loc, n in locations.items() if loc not in places),
        key=lambda x: -x[1],
    )
    plan = [
        (
            "sort",
            loc,
            f"Find {part} with no recorded location"
            if loc == "unknown"
            else f"Sort {part} in {'stock' if loc == typed.PLACES['stock'] else loc}",
            n,
        )
        for loc, n in stock
    ]
    shipped = [loc for loc in locations if places.get(loc) == "customer"]
    if shipped:  # one message to the customer, however many of their stores the plant names
        who = ncr.customer or "the customer"
        pieces = sum(locations[loc] for loc in shipped)
        title = f"Ask {who} to hold the suspect {part}"
        plan.append(("customer", ", ".join(shipped), title, pieces))
    return plan


async def check_range(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, manual: investigation.ManualRange
) -> investigation.Range:
    """Preview a range set by hand: the same numbers the suggestion shows. Read-only."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id)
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
    reason: str = "",
) -> NcrDetail:
    """D3: freeze the chosen suspect range on the NCR, create the containment tasks and move
    it to contained. A run that misses some affected parts needs `reason`: why they differ.
    `actor` comes from require(Action.BLOCK_STOCK)."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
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
            tr = await investigation.trace(
                s,
                ncr.plant_id,
                serials,
                ncr.defect_code,
                await _zone(s, ncr),
                pick,
                await _drift_start(s, ncr.id),
            )
            rng = tr.suggested
            if rng is None or (pick and rng.candidate.id != pick):
                raise AppError(
                    409,
                    "no_range",
                    "No run holds every affected part. Choose one and say why the others differ, "
                    "or set the range by hand.",
                )
            if rng.candidate.missing and len(reason.strip()) < 5:
                n = len(rng.candidate.missing)
                raise AppError(
                    422,
                    "reason_needed",
                    f"{n} affected {rng.unit_kind}{'s are' if n != 1 else ' is'} not in this run. "
                    "Say why you still choose it.",
                    {"missing": rng.candidate.missing},
                )
        if any(x.by_hand for x in await repository.units(s, ncr.id)):
            # An export added after the NCR was raised holds these serials: it is plant data now.
            await repository.mark_traced(s, ncr.id)
            ncr.line = rng.line
        await _contain(
            s,
            actor,
            ncr,
            investigation.to_json(rng)
            | ({"why_not_all": reason.strip()} if rng.candidate.missing else {}),
            reason=manual.reason.strip()
            if manual
            else (reason.strip() if rng.candidate.missing else None),
            ip=ip,
        )
    return await get_detail(sessions, actor, ncr_id)


async def block_listed(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    *,
    rows: list[Listed],
    reason: str,
    ip: str | None,
) -> NcrDetail:
    """D3 with no plant data: block the lots or serials a person lists. `actor` comes from
    require(Action.BLOCK_STOCK)."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "investigating", what="block parts")
        items = await repository.units(s, ncr.id)
        if not any(x.by_hand for x in items):
            raise AppError(409, "in_plant_data", "These parts are in the plant data. Trace them.")
        kind, units = items[0].unit_kind, [Unit(x.serial_no, x.qty_affected) for x in items]
        await _not_in_data(s, ncr.plant_id, kind, units)
        await _contain(
            s, actor, ncr, typed.blocked(kind, units, rows, reason), reason=reason.strip(), ip=ip
        )
    return await get_detail(sessions, actor, ncr_id)


async def _contain(
    s: AsyncSession,
    actor: Actor,
    ncr: Ncr,
    containment: dict[str, Any],
    *,
    reason: str | None,
    ip: str | None,
) -> None:
    """Freeze the suspect parts on the NCR, create the tasks and move it to contained."""
    ncr.containment = containment
    ncr.contained_by, ncr.contained_at = actor.user_id, datetime.now(UTC)
    plan = _plan_tasks(ncr, containment["locations"], containment["places"])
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
    c = containment["candidate"]
    by_hand = bool(containment.get("by_hand"))
    await audit_ncr(
        s,
        actor,
        ncr,
        "ncr.range_confirmed",
        {
            "basis": c["id"],
            "label": c["label"],
            "first_serial": c["first_serial"],
            "last_serial": c["last_serial"],
            "parts": containment["parts"],
            "locations": containment["locations"],
            "tasks": len(plan),
            "reason": reason,
            "by_hand": by_hand,
        }
        | ({"missing": c["missing"]} if c.get("missing") else {})
        | ({"units": containment["units"]} if containment.get("units") else {}),
        ip,
    )
    await audit_ncr(s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip)


async def floor_tasks(sessions: Sessions, actor: Actor, *, limit: int = 50) -> list[FloorTask]:
    """Sorting tasks in the actor's plants (require_any(*TICK_CONTAINMENT)), open first."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        rows = await repository.floor_tasks(s, list(actor.plant_ids), limit)
        labels = await user_labels(s, [t.done_by for t, _ in rows if t.done_by])
        zones = {p.id: p.time_zone for p in await tenancy.plants(s, list(actor.plant_ids))}
    out = []
    for t, n in rows:
        c = (n.containment or {}).get("candidate", {})
        listed = (n.containment or {}).get("units", [])
        out.append(
            FloorTask(
                _task(t, labels),
                zones[n.plant_id],
                n.number,
                n.title,
                n.part_no,
                c.get("first_serial"),
                c.get("last_serial"),
                [
                    u["number"]
                    for u in listed
                    if (u["place"] == "stock" if "place" in u else u["location"] == t.location)
                ],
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
        ncr = await load_ncr(s, actor, task.ncr_id, lock=True)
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
            "time_zone": await _zone(s, ncr),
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
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "contained", what="find causes")
        if (ncr.containment or {}).get("by_hand"):
            raise AppError(
                409, "by_hand", "There is no plant data to compare. Say what changed instead."
            )
        if not ncr.containment or not ncr.line:
            raise AppError(409, "no_range", "Confirm the suspect range first.")
        serials = await repository.items(s, ncr.id)
        found = await investigation.find_causes(
            s,
            ncr.plant_id,
            ncr.line,
            serials,
            ncr.defect_code,
            ncr.containment,
            await _zone(s, ncr),
        )
        by_hand = [f for f in (ncr.findings or {}).get("factors", []) if f["kind"] == "person"]
        ranked = len(found["factors"])
        found["factors"] += [{**f, "id": f"F{i}"} for i, f in enumerate(by_hand, start=ranked + 1)]
        found["computed_at"] = datetime.now(UTC).isoformat()
        ncr.findings = found
        ncr.updated_at = datetime.now(UTC)
        await audit_ncr(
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
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "contained", what="confirm causes")
        findings = dict(ncr.findings or {})
        factors = [dict(f) for f in findings.get("factors", [])]
        hit = next((f for f in factors if f["id"] == factor_id), None)
        if hit is None:
            raise AppError(404, "factor_not_found", "That factor isn't in this NCR's findings.")
        hit["decision"], hit["note"] = (decision or None), note
        findings["factors"] = factors
        ncr.findings = findings
        await audit_ncr(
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
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "contained", what="add causes")
        ncr.findings = typed.add_factor(
            _findings(ncr),
            {
                "key": f"person:{uuid.uuid4().hex[:8]}",
                "group": group,
                "label": label,
                "why": why,
                "decision": "confirmed",
                "by": await _label(s, actor),
            },
        )
        ncr.updated_at = datetime.now(UTC)
        await audit_ncr(
            s, actor, ncr, "ncr.cause_added", {"group": group, "label": label, "why": why}, ip
        )
    return await get_detail(sessions, actor, ncr_id)


def _findings(ncr: Ncr) -> dict[str, Any]:
    """The NCR's findings, or an empty set when there is no plant data to rank."""
    if ncr.findings:
        return ncr.findings
    if (ncr.containment or {}).get("by_hand"):
        return typed.no_findings()
    raise AppError(409, "not_ranked", "Rank the causes first.")


async def _label(s: AsyncSession, actor: Actor) -> str:
    return (await user_labels(s, [actor.user_id])).get(actor.user_id, "")


CHANGE_NOT_FOUND = AppError(404, "change_not_found", "That change isn't on this NCR.")


async def add_change(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    *,
    kind: str,
    started_at: datetime,
    before: str | None,
    after: str,
    equipment_id: str | None,
    reference: str | None,
    ip: str | None,
) -> NcrDetail:
    """What changed before the first bad part, typed by a person (ADR-014). Whether it is the
    cause is the next question (decide_change)."""
    if started_at > datetime.now(UTC):
        raise AppError(422, "in_future", "That time hasn't happened yet. Check the date.")
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "contained", what="say what changed")
        c = await mes.enter_change(
            s,
            tenant_id=actor.tenant_id,
            plant_id=ncr.plant_id,
            ncr_id=ncr.id,
            entered_by=actor.user_id,
            kind=kind,
            started_at=started_at,
            before=before,
            after=after,
            equipment_id=equipment_id,
            reference=reference,
        )
        ncr.updated_at = datetime.now(UTC)
        await audit_ncr(
            s,
            actor,
            ncr,
            "ncr.change_added",
            {
                "change_id": str(c.id),
                "kind": kind,
                "label": typed.change_label(kind, before, after, equipment_id),
                "started_at": started_at.isoformat(),
                "reference": reference,
                "by_hand": True,
            },
            ip,
        )
    return await get_detail(sessions, actor, ncr_id)


async def decide_change(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    change_id: uuid.UUID,
    *,
    cause: bool,
    why: str,
    ip: str | None,
) -> NcrDetail:
    """Is a typed change the cause? Yes needs one line on how the person knows."""
    if cause and len(why) < 5:
        raise AppError(422, "why_needed", "Say how you know. One line is enough.")
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "contained", what="confirm causes")
        c = next((x for x in await mes.entered_changes(s, ncr.id) if x.id == change_id), None)
        if c is None:
            raise CHANGE_NOT_FOUND
        key = f"change:{c.id}"
        found = _findings(ncr)
        decision = "confirmed" if cause else "dismissed"
        ncr.findings = typed.add_factor(
            {**found, "factors": [f for f in found["factors"] if f["key"] != key]},
            {
                "key": key,
                "group": "occurrence",
                "label": typed.change_label(c.kind, c.before, c.after or "", c.equipment_id),
                "why": why,
                "decision": decision,
                "by": await _label(s, actor),
                "change": {
                    "at": c.started_at.isoformat(),
                    "equipment_id": c.equipment_id,
                    "reference": c.reference,
                },
            },
        )
        ncr.updated_at = datetime.now(UTC)
        await audit_ncr(
            s,
            actor,
            ncr,
            "ncr.factor_decided",
            {"factor": key, "decision": decision, "note": why},
            ip,
        )
    return await get_detail(sessions, actor, ncr_id)


async def withdraw_change(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, change_id: uuid.UUID, *, ip: str | None
) -> NcrDetail:
    """Take back a wrong entry, with any cause made from it. The row and the history stay."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "contained", what="take back a change")
        if not await mes.withdraw_change(s, ncr.id, change_id, by=actor.user_id):
            raise CHANGE_NOT_FOUND
        if ncr.findings:
            kept = [f for f in ncr.findings["factors"] if f["key"] != f"change:{change_id}"]
            ncr.findings = {**ncr.findings, "factors": kept}
        ncr.updated_at = datetime.now(UTC)
        await audit_ncr(s, actor, ncr, "ncr.change_withdrawn", {"change_id": str(change_id)}, ip)
    return await get_detail(sessions, actor, ncr_id)


async def confirm_causes(
    sessions: Sessions, actor: Actor, ncr_id: uuid.UUID, *, ip: str | None
) -> NcrDetail:
    """Find cause → Write 8D. Needs at least one confirmed factor and none left undecided.
    D3 is filled from the frozen containment (code, not AI)."""
    detail = await get_detail(sessions, actor, ncr_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "contained", what="confirm causes")
        factors = (ncr.findings or {}).get("factors", [])
        if not any(f.get("decision") == "confirmed" for f in factors):
            raise AppError(409, "no_cause", "Confirm at least one cause before writing the 8D.")
        if any(not f.get("decision") for f in factors):
            raise AppError(409, "undecided", "Confirm or dismiss every ranked factor first.")
        decided = {f["key"] for f in factors}
        if any(f"change:{c.id}" not in decided for c in detail.changes):
            raise AppError(409, "undecided", "Say whether each change you added is the cause.")
        report = dict(ncr.report or {})
        report.setdefault(
            "D3",
            {"source": "code", "text": eightd.d3_text(_facts_input(detail)), "accepted": True},
        )
        ncr.report = report
        before = _move(ncr, "drafting")
        await audit_ncr(
            s,
            actor,
            ncr,
            "ncr.causes_confirmed",
            {"confirmed": [f["key"] for f in factors if f.get("decision") == "confirmed"]},
            ip,
        )
        await audit_ncr(s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip)
    return await get_detail(sessions, actor, ncr_id)


# ---- Slice 4 · Write 8D (AI drafts D2 and D4; people write the rest) --------------------------


def _facts_input(d: NcrDetail) -> dict[str, Any]:
    return {
        "id": d.ncr.id,
        "plant_id": d.ncr.plant_id,
        "time_zone": d.ncr.time_zone,
        "title": d.ncr.title,
        "customer": d.ncr.customer,
        "complaint_ref": d.ncr.complaint_ref,
        "part_no": d.ncr.part_no,
        "line": d.ncr.line,
        "defect_code": d.ncr.defect_code,
        "defect_name": d.ncr.defect_name,
        "description": d.description,
        "serials": d.serials,
        "by_hand": d.by_hand,
        "unit_kind": d.unit_kind,
        "units": [{"number": u.number, "pieces": u.pieces} for u in d.units],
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
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        staff_ids = await masterdata.staff_ids(s, detail.ncr.plant_id)
    drafted = await eightd.draft(
        sessions,
        context_of(actor.session),
        section=section,
        ncr=_facts_input(detail),
        findings=detail.findings,
        staff_ids=staff_ids,
        user_id=actor.user_id,
    )
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "drafting", what="draft the 8D")
        ncr.report = {**(ncr.report or {}), section: drafted}
        await audit_ncr(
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
    whys: list[dict[str, str]] | None = None,
    ip: str | None,
) -> NcrDetail:
    """A person writes a section, edits an AI draft, or accepts it as it is. `whys`: the whole
    5-Why of D4; None leaves it as it is."""
    if section not in eightd.SECTIONS:
        raise AppError(422, "bad_section", "Sections are D1 to D8.")
    if section in eightd.FROM_ACTIONS:
        raise AppError(
            409,
            "from_actions",
            "D5 and D6 come from the actions list. Add or change actions there.",
        )
    if whys is not None and section != "D4":
        raise AppError(422, "bad_section", "The 5-Why belongs to D4.")
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "drafting", what="write the 8D")
        cur = dict((ncr.report or {}).get(section) or {})
        was_ai = cur.get("source") in ("ai", "ai_edited")
        body, rows = eightd.split(cur)
        new = body if text is None else text.strip()
        new_rows = rows if whys is None else eightd.edited_whys(rows, whys)
        if new != body.strip() or new_rows != rows:
            cur["source"] = "ai_edited" if was_ai else "person"
        if section == "D4":
            cur |= {"body": new, "whys": new_rows}
        cur["text"] = eightd.with_whys(new, new_rows)
        if not new.strip():
            raise AppError(422, "empty", "Write something before saving.")
        cur["accepted"] = bool(accept or not was_ai)
        cur["by"] = str(actor.user_id)
        ncr.report = {**(ncr.report or {}), section: cur}
        await audit_ncr(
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
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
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
        await audit_ncr(s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip)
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
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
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
        await audit_ncr(s, actor, ncr, "ncr.reviewed", {"approved": approve, "note": note}, ip)
        await audit_ncr(s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip)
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
    owner_email: str | None = None,
    ip: str | None,
) -> NcrDetail:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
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
            owner_email=owner_email,
            created_by=actor.user_id,
        )
        await _sync_actions(s, ncr)
        await audit_ncr(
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
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
        _need(ncr, "drafting", what="change the actions")
        await capa.remove(s, action_id, ncr_id=ncr.id, plant_ids=(ncr.plant_id,))
        await _sync_actions(s, ncr)
        await audit_ncr(s, actor, ncr, "capa.action_removed", {"action_id": str(action_id)}, ip)
    return await get_detail(sessions, actor, ncr_id)


async def set_action_email(
    sessions: Sessions,
    actor: Actor,
    ncr_id: uuid.UUID,
    action_id: uuid.UUID,
    *,
    email: str | None,
    ip: str | None,
) -> NcrDetail:
    """Where the reminders of an open action go. The approved 8D doesn't show it."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await load_ncr(s, actor, ncr_id)
        _need(ncr, "drafting", "in_review", "approved", what="change who is reminded")
        a = await capa.set_email(s, action_id, ncr_id=ncr.id, email=email)
        said = {"action_id": str(a.id), "title": a.title, "set": email is not None}
        await audit_ncr(s, actor, ncr, "capa.email_changed", said, ip)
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
        ncr = await load_ncr(s, actor, ncr_id)
        _need(ncr, "approved", what="finish actions")
        a = await capa.mark_done(
            s, action_id, plant_ids=(ncr.plant_id,), by=actor.user_id, evidence=evidence
        )
        if a.ncr_id != ncr.id:
            raise capa.NOT_FOUND
        await audit_ncr(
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
        ncr = await load_ncr(s, actor, ncr_id, lock=True)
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
        await audit_ncr(s, actor, ncr, "ncr.status_changed", {"from": before, "to": ncr.status}, ip)
    return await get_detail(sessions, actor, ncr_id)
