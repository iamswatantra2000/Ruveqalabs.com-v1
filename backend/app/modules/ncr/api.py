"""HTTP routes for the ncr module."""

import uuid
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.deps import ClientIpDep, SessionsDep
from app.core.permissions import VIEW_NCRS, Action
from app.modules.identity.service import Actor, require, require_any
from app.modules.ncr import service
from app.modules.ncr.schemas import NcrCreate, NcrList, NcrOut

router = APIRouter(prefix="/ncrs", tags=["ncrs"])

Raiser = Annotated[Actor, Depends(require(Action.RAISE_NCR))]
Viewer = Annotated[Actor, Depends(require_any(*VIEW_NCRS))]


def _out(info: service.NcrInfo) -> NcrOut:
    return NcrOut(**asdict(info))


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_ncr(
    body: NcrCreate, actor: Raiser, sessions: SessionsDep, ip: ClientIpDep
) -> NcrOut:
    info = await service.raise_ncr(sessions, actor, plant_id=body.plant_id, title=body.title, ip=ip)
    return _out(info)


@router.get("")
async def list_ncrs(
    actor: Viewer, sessions: SessionsDep, limit: Annotated[int, Query(ge=1, le=100)] = 50
) -> NcrList:
    items = await service.list_ncrs(sessions, actor, limit=limit)
    return NcrList(items=[_out(i) for i in items], limit=limit)


@router.get("/{ncr_id}")
async def get_ncr(ncr_id: uuid.UUID, actor: Viewer, sessions: SessionsDep) -> NcrOut:
    return _out(await service.get_ncr(sessions, actor, ncr_id))
