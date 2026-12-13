"""HTTP routes for the ncr module: NCRs, trace + containment (D3), floor tasks."""

import uuid
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.deps import ClientIpDep, SessionsDep
from app.core.permissions import TICK_CONTAINMENT, VIEW_NCRS, Action
from app.modules.identity.service import Actor, require, require_any
from app.modules.investigation.service import to_json
from app.modules.ncr import service
from app.modules.ncr.schemas import (
    ConfirmIn,
    DefectRejectsIn,
    DefectRejectsOut,
    FloorTaskList,
    FloorTaskOut,
    NcrCreate,
    NcrDetailOut,
    NcrList,
    NcrOut,
    RejectOut,
    SerialCheckIn,
    SerialCheckOut,
    TaskOut,
    TickIn,
    TraceOut,
)

router = APIRouter(prefix="/ncrs", tags=["ncrs"])
floor_router = APIRouter(tags=["containment"])

Raiser = Annotated[Actor, Depends(require(Action.RAISE_NCR))]
Viewer = Annotated[Actor, Depends(require_any(*VIEW_NCRS))]
Blocker = Annotated[Actor, Depends(require(Action.BLOCK_STOCK))]
Ticker = Annotated[Actor, Depends(require_any(*TICK_CONTAINMENT))]


def _out(info: service.NcrInfo) -> NcrOut:
    return NcrOut(**asdict(info))


def _detail(d: service.NcrDetail) -> NcrDetailOut:
    return NcrDetailOut(
        **asdict(d.ncr),
        description=d.description,
        serials=d.serials,
        containment=d.containment,
        contained_by=d.contained_by,
        tasks=[TaskOut(**asdict(t)) for t in d.tasks],
    )


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_ncr(
    body: NcrCreate, actor: Raiser, sessions: SessionsDep, ip: ClientIpDep
) -> NcrOut:
    info = await service.raise_ncr(
        sessions,
        actor,
        plant_id=body.plant_id,
        title=body.title,
        ip=ip,
        customer=body.customer,
        complaint_ref=body.complaint_ref,
        part_no=body.part_no,
        defect_code=body.defect_code,
        description=body.description,
        serials=body.serials,
        investigate=body.investigate,
    )
    return _out(info)


@router.post("/serial-check")
async def serial_check(body: SerialCheckIn, actor: Raiser, sessions: SessionsDep) -> SerialCheckOut:
    check = await service.check_serials(
        sessions, actor, plant_id=body.plant_id, serials=body.serials
    )
    return SerialCheckOut(**asdict(check))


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


@router.get("/{ncr_id}")
async def get_ncr(ncr_id: uuid.UUID, actor: Viewer, sessions: SessionsDep) -> NcrDetailOut:
    return _detail(await service.get_detail(sessions, actor, ncr_id))


@router.get("/{ncr_id}/trace")
async def get_trace(
    ncr_id: uuid.UUID,
    actor: Viewer,
    sessions: SessionsDep,
    pick: Annotated[str | None, Query(max_length=64)] = None,
) -> TraceOut:
    return TraceOut.model_validate(to_json(await service.trace(sessions, actor, ncr_id, pick)))


@router.post("/{ncr_id}/containment")
async def confirm_containment(
    ncr_id: uuid.UUID, body: ConfirmIn, actor: Blocker, sessions: SessionsDep, ip: ClientIpDep
) -> NcrDetailOut:
    detail = await service.confirm_containment(sessions, actor, ncr_id, pick=body.pick, ip=ip)
    return _detail(detail)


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
