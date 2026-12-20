"""HTTP routes for the ingestion module."""

import uuid
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, Query, UploadFile, status

from app.core.deps import ClientIpDep, SessionsDep, SettingsDep
from app.core.errors import AppError
from app.core.permissions import Access, Action
from app.core.storage import StoreDep
from app.modules.drift import service as drift
from app.modules.identity.service import Actor, context_of, require
from app.modules.ingestion import service
from app.modules.ingestion.schemas import (
    ColumnsIn,
    DataHealth,
    FormatIn,
    ImportDetail,
    ImportList,
    ImportOut,
    LayoutIn,
    MatchOut,
    PlantHealthOut,
)

router = APIRouter(prefix="/imports", tags=["imports"])

Importer = Annotated[Actor, Depends(require(Action.IMPORT_DATA))]
Viewer = Annotated[Actor, Depends(require(Action.IMPORT_DATA, Access.VIEW))]


def _out(info: service.ImportInfo) -> ImportOut:
    d = asdict(info)
    d.pop("issues")
    d.pop("match")
    return ImportOut(**d)


@router.post("", status_code=status.HTTP_201_CREATED)
async def upload(
    actor: Importer,
    sessions: SessionsDep,
    store: StoreDep,
    settings: SettingsDep,
    ip: ClientIpDep,
    plant_id: Annotated[uuid.UUID, Form()],
    file: Annotated[UploadFile, File()],
) -> ImportOut:
    limit = settings.import_max_mb * 1024 * 1024
    data = await file.read(limit + 1)
    if len(data) > limit:
        raise AppError(
            413,
            "file_too_large",
            f"This file is over {settings.import_max_mb} MB. Export one week per file.",
        )
    if not data:
        raise AppError(422, "no_rows", "No rows found.")
    info = await service.upload(
        sessions, store, actor, plant_id=plant_id, file_name=file.filename or "", data=data, ip=ip
    )
    return _out(info)


@router.get("")
async def list_imports(
    actor: Viewer, sessions: SessionsDep, limit: Annotated[int, Query(ge=1, le=100)] = 50
) -> ImportList:
    items = await service.list_imports(sessions, actor, limit=limit)
    return ImportList(items=[_out(i) for i in items], limit=limit)


@router.get("/health")
async def data_health(actor: Viewer, sessions: SessionsDep) -> DataHealth:
    plants = await service.health(sessions, actor)
    return DataHealth(
        plants=[
            PlantHealthOut(
                **{k: v for k, v in asdict(p).items() if k != "last_import"},
                last_import=_out(p.last_import) if p.last_import else None,
            )
            for p in plants
        ]
    )


@router.get("/{import_id}")
async def get_import(import_id: uuid.UUID, actor: Viewer, sessions: SessionsDep) -> ImportDetail:
    return _detail(await service.get_import(sessions, actor, import_id))


def _detail(info: service.ImportInfo) -> ImportDetail:
    issues = info.issues or []
    return ImportDetail(
        **_out(info).model_dump(),
        issues=issues,
        issues_shown=len(issues),
        match=MatchOut.model_validate(info.match) if info.match else None,
    )


@router.post("/{import_id}/format")
async def set_format(
    import_id: uuid.UUID,
    body: FormatIn,
    actor: Importer,
    sessions: SessionsDep,
    store: StoreDep,
    ip: ClientIpDep,
) -> ImportDetail:
    """Say how the file writes its dates and numbers; returns the new check."""
    answers = body.model_dump(exclude_none=True)
    return _detail(
        await service.set_format(sessions, store, actor, import_id, answers=answers, ip=ip)
    )


@router.post("/{import_id}/columns")
async def set_columns(
    import_id: uuid.UUID,
    body: ColumnsIn,
    actor: Importer,
    sessions: SessionsDep,
    store: StoreDep,
    ip: ClientIpDep,
) -> ImportDetail:
    """Say what the file's columns hold; checks the file and saves the layout."""
    sheets = [s.model_dump() for s in body.sheets]
    return _detail(
        await service.set_columns(sessions, store, actor, import_id, sheets=sheets, ip=ip)
    )


@router.patch("/{import_id}/layout")
async def rename_layout(
    import_id: uuid.UUID, body: LayoutIn, actor: Importer, sessions: SessionsDep, ip: ClientIpDep
) -> ImportDetail:
    return _detail(await service.rename_layout(sessions, actor, import_id, name=body.name, ip=ip))


@router.post("/{import_id}/load")
async def load(
    import_id: uuid.UUID,
    actor: Importer,
    sessions: SessionsDep,
    store: StoreDep,
    settings: SettingsDep,
    tasks: BackgroundTasks,
    ip: ClientIpDep,
) -> ImportOut:
    info = await service.load(sessions, store, actor, import_id, ip=ip)
    drift.later(tasks, sessions, settings, context_of(actor.session), info.plant_id)
    return _out(info)


@router.post("/{import_id}/rollback")
async def rollback(
    import_id: uuid.UUID,
    actor: Importer,
    sessions: SessionsDep,
    settings: SettingsDep,
    tasks: BackgroundTasks,
    ip: ClientIpDep,
) -> ImportOut:
    info = await service.rollback(sessions, actor, import_id, ip=ip)
    if info.status == "rolled_back":
        drift.later(tasks, sessions, settings, context_of(actor.session), info.plant_id)
    return _out(info)
