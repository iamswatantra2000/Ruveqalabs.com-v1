"""HTTP routes for the masterdata module: Plant settings (ADR-015). `manage_users` is the plant
admin's right and already covers master data in the spec's matrix."""

import uuid
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.deps import ClientIpDep, SessionsDep
from app.core.permissions import VIEW_NCRS, Access, Action
from app.modules.identity.service import Actor, require, require_any
from app.modules.masterdata import service
from app.modules.masterdata.schemas import (
    DefectChoice,
    DefectChoices,
    DefectsIn,
    IdsIn,
    LimitsIn,
    LocationsIn,
    NewNamesOut,
    SerialFitOut,
    SettingsOut,
    TimeZoneIn,
)

router = APIRouter(prefix="/plants/{plant_id}", tags=["plant settings"])

Admin = Annotated[Actor, Depends(require(Action.MANAGE_USERS))]
Viewer = Annotated[Actor, Depends(require(Action.MANAGE_USERS, Access.VIEW))]
Importer = Annotated[Actor, Depends(require(Action.IMPORT_DATA, Access.VIEW))]
NcrViewer = Annotated[Actor, Depends(require_any(*VIEW_NCRS))]


async def _settings(sessions: SessionsDep, actor: Actor, plant_id: uuid.UUID) -> SettingsOut:
    return SettingsOut(**asdict(await service.settings(sessions, actor, plant_id)))


@router.get("/settings")
async def get_settings(plant_id: uuid.UUID, actor: Viewer, sessions: SessionsDep) -> SettingsOut:
    return await _settings(sessions, actor, plant_id)


@router.get("/new-names")
async def new_names(plant_id: uuid.UUID, actor: Importer, sessions: SessionsDep) -> NewNamesOut:
    """How many names in the plant's data nobody has explained yet (shown after an import)."""
    return NewNamesOut(**asdict(await service.new_names(sessions, actor, plant_id)))


@router.get("/defects")
async def defects(plant_id: uuid.UUID, actor: NcrViewer, sessions: SessionsDep) -> DefectChoices:
    """The plant's defects, for the Raise NCR form."""
    rows = await service.defect_choices(sessions, actor, plant_id)
    return DefectChoices(items=[DefectChoice(code=r.code, name=r.name) for r in rows])


@router.get("/serial-fit")
async def serial_fit(
    plant_id: uuid.UUID,
    actor: Viewer,
    sessions: SessionsDep,
    example: Annotated[str, Query(min_length=1, max_length=60)],
) -> SerialFitOut:
    fits, total = await service.serial_fit(sessions, actor, plant_id, example)
    return SerialFitOut(fits=fits, total=total)


@router.put("/settings/time-zone")
async def set_time_zone(
    plant_id: uuid.UUID, body: TimeZoneIn, actor: Admin, sessions: SessionsDep, ip: ClientIpDep
) -> SettingsOut:
    await service.set_time_zone(sessions, actor, plant_id, body.time_zone, ip=ip)
    return await _settings(sessions, actor, plant_id)


@router.put("/settings/locations")
async def set_locations(
    plant_id: uuid.UUID, body: LocationsIn, actor: Admin, sessions: SessionsDep, ip: ClientIpDep
) -> SettingsOut:
    items = [(x.name, str(x.meaning)) for x in body.items]
    await service.set_locations(sessions, actor, plant_id, items, ip=ip)
    return await _settings(sessions, actor, plant_id)


@router.put("/settings/defects")
async def set_defects(
    plant_id: uuid.UUID, body: DefectsIn, actor: Admin, sessions: SessionsDep, ip: ClientIpDep
) -> SettingsOut:
    items = [(x.code, x.name) for x in body.items]
    await service.set_defects(sessions, actor, plant_id, items, ip=ip)
    return await _settings(sessions, actor, plant_id)


@router.put("/settings/limits")
async def set_limits(
    plant_id: uuid.UUID, body: LimitsIn, actor: Admin, sessions: SessionsDep, ip: ClientIpDep
) -> SettingsOut:
    items = [service.LimitInfo(**x.model_dump()) for x in body.items]
    await service.set_limits(sessions, actor, plant_id, items, body.removed, ip=ip)
    return await _settings(sessions, actor, plant_id)


@router.put("/settings/ids")
async def set_ids(
    plant_id: uuid.UUID, body: IdsIn, actor: Admin, sessions: SessionsDep, ip: ClientIpDep
) -> SettingsOut:
    await service.set_ids(
        sessions,
        actor,
        plant_id,
        serial_example=body.serial_example,
        staff_id_example=body.staff_id_example,
        ip=ip,
    )
    return await _settings(sessions, actor, plant_id)
