"""HTTP routes for the studio module (Rlabs Studio)."""

import uuid
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile, status

from app.core.deps import ClientIpDep, SessionsDep
from app.core.errors import AppError
from app.core.permissions import Access, Action
from app.core.storage import StoreDep
from app.modules.identity.service import Actor, require
from app.modules.studio import service
from app.modules.studio.schemas import (
    CompareOut,
    FileOut,
    LinesOut,
    PastPartsOut,
    StationOut,
    WelcomeOut,
)

router = APIRouter(prefix="/studio", tags=["studio"])

Viewer = Annotated[Actor, Depends(require(Action.EDIT_PROCESS, Access.VIEW))]
Loader = Annotated[Actor, Depends(require(Action.EDIT_PROCESS))]


async def _bytes(file: UploadFile, instead: str) -> bytes:
    limit = service.MAX_FILE_MB * 1024 * 1024
    data = await file.read(limit + 1)
    if len(data) > limit:
        raise AppError(
            413, "file_too_large", f"This file is over {service.MAX_FILE_MB} MB. {instead}"
        )
    return data


@router.post("/files", status_code=status.HTTP_201_CREATED)
async def load(
    actor: Loader,
    sessions: SessionsDep,
    store: StoreDep,
    ip: ClientIpDep,
    plant_id: Annotated[uuid.UUID, Form()],
    file: Annotated[UploadFile, File()],
) -> FileOut:
    data = await _bytes(file, "Export one line at a time.")
    stations = await service.load(
        sessions, store, actor, plant_id=plant_id, file_name=file.filename or "", data=data, ip=ip
    )
    return FileOut.model_validate({"stations": [asdict(s) for s in stations]})


@router.get("/lines")
async def lines(actor: Viewer, sessions: SessionsDep) -> LinesOut:
    return LinesOut.model_validate(
        {"lines": [asdict(x) for x in await service.lines(sessions, actor)]}
    )


@router.get("/stations/{process_id}")
async def station(
    process_id: uuid.UUID,
    actor: Viewer,
    sessions: SessionsDep,
    version: Annotated[uuid.UUID | None, Query(description="Leave out for the highest.")] = None,
) -> StationOut:
    return StationOut.model_validate(
        asdict(await service.station(sessions, actor, process_id, version))
    )


@router.post("/stations/{process_id}/parts", status_code=status.HTTP_201_CREATED)
async def load_past_parts(
    process_id: uuid.UUID,
    actor: Loader,
    sessions: SessionsDep,
    ip: ClientIpDep,
    file: Annotated[UploadFile, File()],
) -> PastPartsOut:
    data = await _bytes(file, "Export a shorter time.")
    return PastPartsOut.model_validate(
        asdict(
            await service.load_past_parts(
                sessions, actor, process_id, file_name=file.filename or "", data=data, ip=ip
            )
        )
    )


@router.get("/stations/{process_id}/compare")
async def compare(
    process_id: uuid.UUID,
    before: uuid.UUID,
    after: uuid.UUID,
    actor: Viewer,
    sessions: SessionsDep,
) -> CompareOut:
    return CompareOut.model_validate(
        asdict(await service.compare_versions(sessions, actor, process_id, before, after))
    )


@router.get("/stations/{process_id}/compare.csv")
async def compare_download(
    process_id: uuid.UUID,
    before: uuid.UUID,
    after: uuid.UUID,
    actor: Viewer,
    sessions: SessionsDep,
    ip: ClientIpDep,
) -> Response:
    body = await service.compare_download(sessions, actor, process_id, before, after, ip=ip)
    return Response(
        body,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="compare.csv"'},
    )


@router.get("/welcome")
async def welcome(actor: Viewer, sessions: SessionsDep) -> WelcomeOut:
    return WelcomeOut(seen=await service.welcomed(sessions, actor))


@router.post("/welcome", status_code=status.HTTP_204_NO_CONTENT)
async def welcome_seen(actor: Viewer, sessions: SessionsDep) -> None:
    await service.set_welcomed(sessions, actor)
