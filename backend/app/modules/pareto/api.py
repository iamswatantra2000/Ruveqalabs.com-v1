"""HTTP routes for the pareto module."""

import csv
import io
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response

from app.core.deps import ClientIpDep, SessionsDep
from app.core.permissions import Access, Action
from app.modules.identity.service import Actor, require
from app.modules.pareto import service
from app.modules.pareto.schemas import DetailOut, OverviewOut

router = APIRouter(prefix="/pareto", tags=["pareto"])

# A Pareto is where an investigation starts: everyone who may view 8D investigations sees it.
Viewer = Annotated[Actor, Depends(require(Action.INVESTIGATE_8D, Access.VIEW))]
Weeks = Annotated[int | None, Query(description="4 or 13; leave out for all the data.")]
Line = Annotated[str | None, Query(max_length=200)]
Station = Annotated[str | None, Query(max_length=200)]
PartNo = Annotated[str | None, Query(max_length=200)]

COLUMNS = ["code", "name", "parts", "share", "running", "rate", "rising"]


@router.get("")
async def overview(
    actor: Viewer,
    sessions: SessionsDep,
    weeks: Weeks = None,
    line: Line = None,
    station: Station = None,
    part_no: PartNo = None,
) -> OverviewOut:
    where = service.where_of(line, station, part_no)
    return OverviewOut.model_validate(asdict(await service.overview(sessions, actor, weeks, where)))


@router.get("/download.csv")
async def download(
    actor: Viewer,
    sessions: SessionsDep,
    ip: ClientIpDep,
    weeks: Weeks = None,
    line: Line = None,
    station: Station = None,
    part_no: PartNo = None,
) -> Response:
    where = service.where_of(line, station, part_no)
    bars = await service.download(sessions, actor, weeks, where, ip=ip)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=COLUMNS, extrasaction="ignore")
    w.writeheader()
    for b in bars:
        w.writerow(asdict(b))
    return Response(
        out.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="defect-pareto.csv"'},
    )


@router.get("/{code}")
async def detail(
    actor: Viewer,
    sessions: SessionsDep,
    code: Annotated[str, Path(max_length=100, description='A defect code, or "no-code".')],
    weeks: Weeks = None,
    line: Line = None,
    station: Station = None,
    part_no: PartNo = None,
    all: Annotated[bool, Query(description="Up to 1,000 rejected parts, not 10.")] = False,  # noqa: A002
) -> DetailOut:
    where = service.where_of(line, station, part_no)
    found = await service.detail(sessions, actor, code, weeks, where, all_parts=all)
    return DetailOut.model_validate(asdict(found))
