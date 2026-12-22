"""HTTP routes for the capability module."""

import csv
import io
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response

from app.core.deps import ClientIpDep, SessionsDep
from app.core.permissions import Access, Action
from app.modules.capability import service
from app.modules.capability.schemas import DetailOut, OverviewOut
from app.modules.identity.service import Actor, require

router = APIRouter(prefix="/capability", tags=["capability"])

Viewer = Annotated[Actor, Depends(require(Action.ACT_ON_SPC, Access.VIEW))]
Weeks = Annotated[int | None, Query(description="4 or 13; leave out for all the data.")]

COLUMNS = [
    "plant_code", "line", "station", "equipment_id", "tool", "parameter", "unit", "part_no",
    "low", "high", "parts", "mean", "cp", "cpk", "pp", "ppk", "level", "says",
]  # fmt: skip


@router.get("")
async def overview(actor: Viewer, sessions: SessionsDep, weeks: Weeks = None) -> OverviewOut:
    return OverviewOut.model_validate(asdict(await service.overview(sessions, actor, weeks)))


@router.get("/download.csv")
async def download(
    actor: Viewer, sessions: SessionsDep, ip: ClientIpDep, weeks: Weeks = None
) -> Response:
    rows = await service.download(sessions, actor, weeks, ip=ip)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=COLUMNS, extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow(asdict(r))
    return Response(
        out.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="process-capability.csv"'},
    )


@router.get("/{key}")
async def detail(
    actor: Viewer,
    sessions: SessionsDep,
    key: Annotated[str, Path(max_length=600)],
    weeks: Weeks = None,
) -> DetailOut:
    return DetailOut.model_validate(asdict(await service.detail(sessions, actor, key, weeks)))
