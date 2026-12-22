"""HTTP routes for the ncr module: NCRs, trace + containment (D3), floor tasks."""

import uuid
from dataclasses import asdict
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, File, Form, Path, Query, Response, UploadFile, status
from fastapi.concurrency import run_in_threadpool
from pydantic import StringConstraints

from app.core.deps import ClientIpDep, SessionsDep
from app.core.errors import AppError
from app.core.permissions import TICK_CONTAINMENT, VIEW_NCRS, Access, Action
from app.core.storage import StoreDep
from app.modules.eightd import form, pdf, word
from app.modules.eightd.service import for_customer
from app.modules.identity.service import Actor, require, require_any
from app.modules.investigation.service import ManualRange, to_json
from app.modules.ncr import photos, service
from app.modules.ncr.by_hand import Listed
from app.modules.ncr.schemas import (
    ActionDoneIn,
    ActionIn,
    ActionOut,
    CauseIn,
    ChangeDecisionIn,
    ChangeEntryOut,
    ChangeIn,
    ComplaintIn,
    ComplaintOut,
    ConfirmIn,
    DecisionIn,
    DefectRejectsIn,
    DefectRejectsOut,
    DueIn,
    EmailIn,
    FloorTaskList,
    FloorTaskOut,
    HistoryItemOut,
    HistoryOut,
    LateList,
    LateOut,
    ManualRangeIn,
    NcrCreate,
    NcrDetailOut,
    NcrList,
    NcrOut,
    NcrUpdate,
    PhotoOut,
    PulseOut,
    RangeOut,
    RejectOut,
    ReviewIn,
    SectionIn,
    SerialCheckIn,
    SerialCheckOut,
    SupplierHintList,
    SupplierHintOut,
    SupplierIn,
    TaskOut,
    TickIn,
    TraceOut,
    UnitOut,
)

router = APIRouter(prefix="/ncrs", tags=["ncrs"])
floor_router = APIRouter(tags=["containment"])

Raiser = Annotated[Actor, Depends(require(Action.RAISE_NCR))]
Viewer = Annotated[Actor, Depends(require_any(*VIEW_NCRS))]
Blocker = Annotated[Actor, Depends(require(Action.BLOCK_STOCK))]
Ticker = Annotated[Actor, Depends(require_any(*TICK_CONTAINMENT))]
Investigator = Annotated[Actor, Depends(require(Action.INVESTIGATE_8D))]
Approver = Annotated[Actor, Depends(require(Action.APPROVE_8D))]
SupplierMarker = Annotated[
    Actor,
    Depends(
        require_any((Action.INVESTIGATE_8D, Access.DO), (Action.SUPPLIER_COMPLAINTS, Access.DO))
    ),
]
Actioner = Annotated[
    Actor,
    Depends(require_any((Action.INVESTIGATE_8D, Access.DO), (Action.APPROVE_8D, Access.DO))),
]


def _form(body: NcrUpdate) -> dict[str, Any]:
    """The NCR form as service arguments."""
    return body.model_dump(exclude={"lots"}) | {"lots": [(x.number, x.pieces) for x in body.lots]}


def _out(info: service.NcrInfo) -> NcrOut:
    return NcrOut(**asdict(info))


def _detail(d: service.NcrDetail) -> NcrDetailOut:
    return NcrDetailOut(
        **asdict(d.ncr),
        description=d.description,
        serials=d.serials,
        containment=d.containment,
        contained_by=d.contained_by,
        by_hand=d.by_hand,
        unit_kind=d.unit_kind,
        units=[UnitOut(**asdict(u)) for u in d.units],
        changes=[ChangeEntryOut.model_validate(asdict(c)) for c in d.changes],
        entered_by=d.entered_by,
        tasks=[TaskOut(**asdict(t)) for t in d.tasks],
        findings=d.findings,
        report=d.report,
        actions=[ActionOut(**asdict(a)) for a in d.actions],
        people=d.people,
        review_note=d.review_note,
        submitted_at=d.submitted_at,
        approved_at=d.approved_at,
        closed_at=d.closed_at,
        ai_available=d.ai_available,
        approvers=d.approvers,
        photos=[PhotoOut(**asdict(p)) for p in d.photos],
        plant_name=d.plant_name,
    )


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_ncr(
    body: NcrCreate, actor: Raiser, sessions: SessionsDep, ip: ClientIpDep
) -> NcrOut:
    return _out(await service.raise_ncr(sessions, actor, ip=ip, **_form(body)))


@router.post("/serial-check")
async def serial_check(body: SerialCheckIn, actor: Raiser, sessions: SessionsDep) -> SerialCheckOut:
    check = await service.check_serials(
        sessions, actor, plant_id=body.plant_id, serials=body.serials
    )
    return SerialCheckOut(**asdict(check))


@router.post("/read-complaint")
async def read_complaint(body: ComplaintIn, actor: Raiser, sessions: SessionsDep) -> ComplaintOut:
    return ComplaintOut(
        **await service.read_complaint(sessions, actor, plant_id=body.plant_id, text=body.text)
    )


@router.post("/defect-rejects")
async def defect_rejects(
    body: DefectRejectsIn, actor: Raiser, sessions: SessionsDep
) -> DefectRejectsOut:
    found = await service.defect_rejects(
        sessions,
        actor,
        plant_id=body.plant_id,
        defect_code=body.defect_code,
        import_id=body.import_id,
    )
    return DefectRejectsOut(
        import_id=found.import_id,
        defect_code=found.defect_code,
        total=found.total,
        rejects=[RejectOut(**asdict(r)) for r in found.rejects],
    )


@router.get("")
async def list_ncrs(
    actor: Viewer, sessions: SessionsDep, limit: Annotated[int, Query(ge=1, le=100)] = 50
) -> NcrList:
    items = await service.list_ncrs(sessions, actor, limit=limit)
    return NcrList(items=[_out(i) for i in items], limit=limit)


@router.get("/pulse")
async def get_pulse(actor: Viewer, sessions: SessionsDep) -> PulseOut:
    """Plant numbers for the Quality Intelligence dashboard. Declared before /{ncr_id}."""
    return PulseOut(**asdict(await service.pulse(sessions, actor)))


@router.get("/late")
async def list_late(actor: Viewer, sessions: SessionsDep) -> LateList:
    """Late 8Ds and late actions, most days late first. Declared before /{ncr_id}."""
    fields = LateOut.model_fields.keys() - {"has_email"}
    return LateList(
        items=[
            LateOut(**{k: getattr(x, k) for k in fields}, has_email=bool(x.owner_email))
            for x in await service.list_late(sessions, actor)
        ]
    )


@router.put("/{ncr_id}/due")
async def set_due(
    ncr_id: uuid.UUID, body: DueIn, actor: Actioner, sessions: SessionsDep, ip: ClientIpDep
) -> NcrDetailOut:
    return _detail(await service.set_due(sessions, actor, ncr_id, body.due_on, ip=ip))


@router.put("/{ncr_id}/supplier")
async def set_supplier(
    ncr_id: uuid.UUID,
    body: SupplierIn,
    actor: SupplierMarker,
    sessions: SessionsDep,
    ip: ClientIpDep,
) -> NcrDetailOut:
    """Mark the supplier that caused this NCR, or clear it. A person decides; never the app."""
    return _detail(await service.set_supplier(sessions, actor, ncr_id, body.supplier_code, ip=ip))


@router.get("/{ncr_id}/suppliers")
async def supplier_hints(
    ncr_id: uuid.UUID, actor: Viewer, sessions: SessionsDep
) -> SupplierHintList:
    """Suppliers whose lots are in this NCR's parts: suggestions for the person who decides."""
    found = await service.supplier_hints(sessions, actor, ncr_id)
    return SupplierHintList(items=[SupplierHintOut(**asdict(h)) for h in found])


@router.get("/{ncr_id}")
async def get_ncr(ncr_id: uuid.UUID, actor: Viewer, sessions: SessionsDep) -> NcrDetailOut:
    return _detail(await service.get_detail(sessions, actor, ncr_id))


@router.put("/{ncr_id}")
async def update_ncr(
    ncr_id: uuid.UUID, body: NcrUpdate, actor: Raiser, sessions: SessionsDep, ip: ClientIpDep
) -> NcrOut:
    """Finish a draft, or fix the complaint and serials before the range is confirmed."""
    return _out(await service.update_ncr(sessions, actor, ncr_id, ip=ip, **_form(body)))


@router.get("/{ncr_id}/history")
async def get_history(ncr_id: uuid.UUID, actor: Viewer, sessions: SessionsDep) -> HistoryOut:
    items = await service.history(sessions, actor, ncr_id)
    return HistoryOut(items=[HistoryItemOut(**asdict(i)) for i in items])


async def _report(
    sessions: SessionsDep, store: StoreDep, actor: Viewer, ncr_id: uuid.UUID
) -> tuple[NcrDetailOut, dict[str, Any], dict[str, bytes]]:
    detail = _detail(await service.get_detail(sessions, actor, ncr_id))
    pictures = await photos.read_all(sessions, store, actor, ncr_id) if detail.photos else {}
    return detail, for_customer(detail.model_dump(mode="json")), pictures


def _file(data: bytes, media_type: str, name: str) -> Response:
    headers = {"content-disposition": f'attachment; filename="{name}"'}
    return Response(data, media_type=media_type, headers=headers)


@router.get("/{ncr_id}/report.docx")
async def get_report_word(
    ncr_id: uuid.UUID, actor: Viewer, sessions: SessionsDep, store: StoreDep
) -> Response:
    """The same 8D as an editable Word file."""
    detail, ncr, pictures = await _report(sessions, store, actor, ncr_id)
    data = await run_in_threadpool(word.build, ncr, pictures)
    return _file(data, word.MEDIA_TYPE, f"8D-{detail.number}.docx")


@router.get("/{ncr_id}/customer-form.docx")
async def get_customer_form(
    ncr_id: uuid.UUID, actor: Viewer, sessions: SessionsDep, store: StoreDep
) -> Response:
    """The 8D in the customer's form: a Word template with its {{fields}} filled."""
    detail, ncr, pictures = await _report(sessions, store, actor, ncr_id)
    data = await run_in_threadpool(form.build, ncr, pictures)
    return _file(data, word.MEDIA_TYPE, f"8D-{detail.number}-customer-form.docx")


@router.get("/{ncr_id}/report.pdf")
async def get_report_pdf(
    ncr_id: uuid.UUID, actor: Viewer, sessions: SessionsDep, store: StoreDep
) -> Response:
    detail, ncr, pictures = await _report(sessions, store, actor, ncr_id)
    data = await run_in_threadpool(pdf.build, ncr, pictures)
    return _file(data, "application/pdf", f"8D-{detail.number}.pdf")


@router.post("/{ncr_id}/photos", status_code=status.HTTP_201_CREATED)
async def add_photo(
    ncr_id: uuid.UUID,
    actor: Actioner,
    sessions: SessionsDep,
    store: StoreDep,
    ip: ClientIpDep,
    section: Annotated[Literal["D2", "D3", "D4", "D6"], Form()],
    caption: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=3, max_length=200), Form()
    ],
    file: Annotated[UploadFile, File()],
) -> NcrDetailOut:
    limit = photos.MAX_MB * 1024 * 1024
    data = await file.read(limit + 1)
    if len(data) > limit:
        raise AppError(413, "file_too_large", f"This photo is over {photos.MAX_MB} MB.")
    detail = await photos.add(
        sessions, store, actor, ncr_id, section=section, caption=caption, data=data, ip=ip
    )
    return _detail(detail)


@router.get("/{ncr_id}/photos/{photo_id}")
async def get_photo(
    ncr_id: uuid.UUID, photo_id: uuid.UUID, actor: Viewer, sessions: SessionsDep, store: StoreDep
) -> Response:
    data = await photos.read(sessions, store, actor, ncr_id, photo_id)
    headers = {"cache-control": "private, max-age=3600", "x-content-type-options": "nosniff"}
    return Response(data, media_type="image/jpeg", headers=headers)


@router.delete("/{ncr_id}/photos/{photo_id}")
async def remove_photo(
    ncr_id: uuid.UUID,
    photo_id: uuid.UUID,
    actor: Actioner,
    sessions: SessionsDep,
    store: StoreDep,
    ip: ClientIpDep,
) -> NcrDetailOut:
    return _detail(await photos.remove(sessions, store, actor, ncr_id, photo_id, ip=ip))


@router.get("/{ncr_id}/trace")
async def get_trace(
    ncr_id: uuid.UUID,
    actor: Viewer,
    sessions: SessionsDep,
    pick: Annotated[str | None, Query(max_length=64)] = None,
) -> TraceOut:
    return TraceOut.model_validate(to_json(await service.trace(sessions, actor, ncr_id, pick)))


@router.post("/{ncr_id}/range-check")
async def check_range(
    ncr_id: uuid.UUID, body: ManualRangeIn, actor: Blocker, sessions: SessionsDep
) -> RangeOut:
    """What a range set by hand would block. Changes nothing."""
    manual = ManualRange(**body.model_dump())
    return RangeOut.model_validate(
        to_json(await service.check_range(sessions, actor, ncr_id, manual))
    )


@router.post("/{ncr_id}/containment")
async def confirm_containment(
    ncr_id: uuid.UUID, body: ConfirmIn, actor: Blocker, sessions: SessionsDep, ip: ClientIpDep
) -> NcrDetailOut:
    manual = ManualRange(**body.manual.model_dump()) if body.manual else None
    if body.listed:
        rows = [Listed(**u.model_dump()) for u in body.listed.units]
        return _detail(
            await service.block_listed(
                sessions, actor, ncr_id, rows=rows, reason=body.listed.reason, ip=ip
            )
        )
    detail = await service.confirm_containment(
        sessions, actor, ncr_id, pick=body.pick, manual=manual, reason=body.reason, ip=ip
    )
    return _detail(detail)


@router.post("/{ncr_id}/findings")
async def find_causes(
    ncr_id: uuid.UUID, actor: Investigator, sessions: SessionsDep, ip: ClientIpDep
) -> NcrDetailOut:
    """Find cause: rank the factors (code only) and freeze them on the NCR."""
    return _detail(await service.find_causes(sessions, actor, ncr_id, ip=ip))


@router.post("/{ncr_id}/findings/{factor_id}/decision")
async def decide_factor(
    ncr_id: uuid.UUID,
    factor_id: Annotated[str, Path(max_length=16)],
    body: DecisionIn,
    actor: Investigator,
    sessions: SessionsDep,
    ip: ClientIpDep,
) -> NcrDetailOut:
    detail = await service.decide_factor(
        sessions, actor, ncr_id, factor_id, decision=body.decision, note=body.note, ip=ip
    )
    return _detail(detail)


@router.post("/{ncr_id}/findings/causes")
async def add_cause(
    ncr_id: uuid.UUID, body: CauseIn, actor: Investigator, sessions: SessionsDep, ip: ClientIpDep
) -> NcrDetailOut:
    """Add a cause by hand next to the ranked ones; it counts as confirmed."""
    detail = await service.add_cause(
        sessions, actor, ncr_id, group=body.group, label=body.label, why=body.why, ip=ip
    )
    return _detail(detail)


@router.post("/{ncr_id}/changes")
async def add_change(
    ncr_id: uuid.UUID, body: ChangeIn, actor: Investigator, sessions: SessionsDep, ip: ClientIpDep
) -> NcrDetailOut:
    """What changed before the first bad part, typed by a person."""
    return _detail(await service.add_change(sessions, actor, ncr_id, ip=ip, **body.model_dump()))


@router.post("/{ncr_id}/changes/{change_id}/decision")
async def decide_change(
    ncr_id: uuid.UUID,
    change_id: uuid.UUID,
    body: ChangeDecisionIn,
    actor: Investigator,
    sessions: SessionsDep,
    ip: ClientIpDep,
) -> NcrDetailOut:
    """Is this change the cause?"""
    detail = await service.decide_change(
        sessions, actor, ncr_id, change_id, cause=body.cause, why=body.why, ip=ip
    )
    return _detail(detail)


@router.post("/{ncr_id}/changes/{change_id}/withdraw")
async def withdraw_change(
    ncr_id: uuid.UUID,
    change_id: uuid.UUID,
    actor: Investigator,
    sessions: SessionsDep,
    ip: ClientIpDep,
) -> NcrDetailOut:
    """Take back a wrong entry. The row and the history stay."""
    return _detail(await service.withdraw_change(sessions, actor, ncr_id, change_id, ip=ip))


@router.post("/{ncr_id}/causes/confirm")
async def confirm_causes(
    ncr_id: uuid.UUID, actor: Investigator, sessions: SessionsDep, ip: ClientIpDep
) -> NcrDetailOut:
    """Find cause -> Write 8D."""
    return _detail(await service.confirm_causes(sessions, actor, ncr_id, ip=ip))


@router.post("/{ncr_id}/report/{section}/draft")
async def draft_section(
    ncr_id: uuid.UUID,
    section: Annotated[str, Path(pattern="^D[1-8]$")],
    actor: Investigator,
    sessions: SessionsDep,
    ip: ClientIpDep,
) -> NcrDetailOut:
    """AI draft of D2 or D4, cited to the findings; stored unaccepted."""
    return _detail(await service.draft_section(sessions, actor, ncr_id, section, ip=ip))


@router.put("/{ncr_id}/report/{section}")
async def save_section(
    ncr_id: uuid.UUID,
    section: Annotated[str, Path(pattern="^D[1-8]$")],
    body: SectionIn,
    actor: Investigator,
    sessions: SessionsDep,
    ip: ClientIpDep,
) -> NcrDetailOut:
    whys = None if body.whys is None else [w.model_dump() for w in body.whys]
    detail = await service.save_section(
        sessions, actor, ncr_id, section, text=body.text, accept=body.accept, whys=whys, ip=ip
    )
    return _detail(detail)


@router.post("/{ncr_id}/submit")
async def submit(
    ncr_id: uuid.UUID, actor: Investigator, sessions: SessionsDep, ip: ClientIpDep
) -> NcrDetailOut:
    """Write 8D -> Approve."""
    return _detail(await service.submit(sessions, actor, ncr_id, ip=ip))


@router.post("/{ncr_id}/review")
async def review(
    ncr_id: uuid.UUID, body: ReviewIn, actor: Approver, sessions: SessionsDep, ip: ClientIpDep
) -> NcrDetailOut:
    """Approve, or return with a reason. The sender can't approve."""
    detail = await service.review(
        sessions, actor, ncr_id, approve=body.approve, note=body.note, ip=ip
    )
    return _detail(detail)


@router.post("/{ncr_id}/actions")
async def add_action(
    ncr_id: uuid.UUID, body: ActionIn, actor: Actioner, sessions: SessionsDep, ip: ClientIpDep
) -> NcrDetailOut:
    detail = await service.add_action(
        sessions,
        actor,
        ncr_id,
        kind=body.kind,
        title=body.title,
        owner=body.owner,
        due_on=body.due_on,
        check=body.check or None,
        owner_email=body.owner_email,
        ip=ip,
    )
    return _detail(detail)


@router.delete("/{ncr_id}/actions/{action_id}")
async def remove_action(
    ncr_id: uuid.UUID,
    action_id: uuid.UUID,
    actor: Actioner,
    sessions: SessionsDep,
    ip: ClientIpDep,
) -> NcrDetailOut:
    return _detail(await service.remove_action(sessions, actor, ncr_id, action_id, ip=ip))


@router.put("/{ncr_id}/actions/{action_id}/email")
async def set_action_email(
    ncr_id: uuid.UUID,
    action_id: uuid.UUID,
    body: EmailIn,
    actor: Actioner,
    sessions: SessionsDep,
    ip: ClientIpDep,
) -> NcrDetailOut:
    """Who is reminded when this action is late; null stops the reminders."""
    detail = await service.set_action_email(
        sessions, actor, ncr_id, action_id, email=body.email, ip=ip
    )
    return _detail(detail)


@router.post("/{ncr_id}/actions/{action_id}/done")
async def finish_action(
    ncr_id: uuid.UUID,
    action_id: uuid.UUID,
    body: ActionDoneIn,
    actor: Actioner,
    sessions: SessionsDep,
    ip: ClientIpDep,
) -> NcrDetailOut:
    detail = await service.finish_action(
        sessions, actor, ncr_id, action_id, evidence=body.evidence, ip=ip
    )
    return _detail(detail)


@router.post("/{ncr_id}/close")
async def close(
    ncr_id: uuid.UUID, actor: Approver, sessions: SessionsDep, ip: ClientIpDep
) -> NcrDetailOut:
    """Act and close -> Closed, once every action is done."""
    return _detail(await service.close(sessions, actor, ncr_id, ip=ip))


@floor_router.get("/floor/tasks")
async def floor_tasks(actor: Ticker, sessions: SessionsDep) -> FloorTaskList:
    items = await service.floor_tasks(sessions, actor)
    return FloorTaskList(
        items=[FloorTaskOut(**{**asdict(f), "task": TaskOut(**asdict(f.task))}) for f in items]
    )


@floor_router.post("/containment-tasks/{task_id}/done")
async def tick_task(
    task_id: uuid.UUID, body: TickIn, actor: Ticker, sessions: SessionsDep, ip: ClientIpDep
) -> TaskOut:
    return TaskOut(
        **asdict(await service.tick_task(sessions, actor, task_id, note=body.note, ip=ip))
    )
