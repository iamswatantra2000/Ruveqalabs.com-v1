"""HTTP routes for the drift module (SPC drift warnings)."""

import uuid
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Query

from app.core.deps import ClientIpDep, SessionsDep, SettingsDep
from app.core.permissions import Access, Action
from app.modules.drift import service
from app.modules.drift.schemas import (
    CheckedIn,
    CountOut,
    DriftOut,
    EmailIn,
    PartsOut,
    WarningDetail,
)
from app.modules.identity.service import Actor, context_of, require
from app.modules.tenancy.service import PlantInfo

router = APIRouter(prefix="/drift", tags=["drift"])

Viewer = Annotated[Actor, Depends(require(Action.ACT_ON_SPC, Access.VIEW))]
Engineer = Annotated[Actor, Depends(require(Action.ACT_ON_SPC))]


def _detail(found: tuple[service.WarningInfo, PlantInfo]) -> WarningDetail:
    info, plant = found
    return WarningDetail.model_validate(asdict(info) | {"time_zone": plant.time_zone})


@router.get("")
async def overview(
    actor: Viewer, sessions: SessionsDep, settings: SettingsDep, tasks: BackgroundTasks
) -> DriftOut:
    """Also starts a check that still waits, for example after a restart."""
    found = await service.overview(sessions, actor)
    for plant_id in found.due:
        service.later(tasks, sessions, settings, context_of(actor.session), plant_id)
    return DriftOut.model_validate(asdict(found))


@router.get("/count")
async def count(actor: Viewer, sessions: SessionsDep) -> CountOut:
    return CountOut(open=await service.open_count(sessions, actor))


@router.put("/emails", status_code=204)
async def emails(body: EmailIn, actor: Viewer, sessions: SessionsDep) -> None:
    """Drift emails on or off, for the signed-in person only."""
    await service.set_emails(sessions, actor, body.on)


@router.get("/{warning_id}")
async def get(warning_id: uuid.UUID, actor: Viewer, sessions: SessionsDep) -> WarningDetail:
    return _detail(await service.get(sessions, actor, warning_id))


@router.get("/{warning_id}/parts")
async def parts(
    warning_id: uuid.UUID,
    actor: Viewer,
    sessions: SessionsDep,
    limit: Annotated[int, Query(ge=1, le=500)] = 50,
    offset: Annotated[int, Query(ge=0, le=100_000_000)] = 0,
) -> PartsOut:
    n, outside, rows = await service.parts(sessions, actor, warning_id, limit=limit, offset=offset)
    return PartsOut.model_validate(
        {"parts": n, "outside": outside, "rows": [asdict(r) for r in rows]}
    )


@router.post("/{warning_id}/checked")
async def checked(
    warning_id: uuid.UUID,
    body: CheckedIn,
    actor: Engineer,
    sessions: SessionsDep,
    settings: SettingsDep,
    tasks: BackgroundTasks,
    ip: ClientIpDep,
) -> WarningDetail:
    found = await service.close(
        sessions, actor, warning_id, reason=body.reason, ncr_id=body.ncr_id, ip=ip
    )
    service.later(tasks, sessions, settings, context_of(actor.session), found[0].plant_id)
    return _detail(found)
