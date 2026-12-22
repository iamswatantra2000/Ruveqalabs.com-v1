"""HTTP routes for the supplier_quality module."""

import csv
import io
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response

from app.core.deps import ClientIpDep, SessionsDep
from app.core.permissions import Access, Action
from app.modules.identity.service import Actor, require
from app.modules.supplier_quality import service
from app.modules.supplier_quality.schemas import SupplierDetailOut, SupplierListOut

router = APIRouter(prefix="/suppliers", tags=["suppliers"])

Viewer = Annotated[Actor, Depends(require(Action.SUPPLIER_COMPLAINTS, Access.VIEW))]
Days = Annotated[int | None, Query(description="30, 90 or 365; leave out for all the data.")]

COLUMNS = [
    "supplier", "lots", "parts_built", "ncrs_open", "ncrs_closed", "parts_reported", "ppm",
    "median_days_to_close",
]  # fmt: skip


@router.get("")
async def overview(actor: Viewer, sessions: SessionsDep, days: Days = None) -> SupplierListOut:
    return SupplierListOut.model_validate(asdict(await service.overview(sessions, actor, days)))


@router.get("/download.csv")
async def download(
    actor: Viewer, sessions: SessionsDep, ip: ClientIpDep, days: Days = None
) -> Response:
    rows = await service.download(sessions, actor, days, ip=ip)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=COLUMNS)
    w.writeheader()
    for r in rows:
        w.writerow(asdict(r))
    return Response(
        out.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="supplier-quality.csv"'},
    )


@router.get("/{supplier}")
async def detail(
    actor: Viewer,
    sessions: SessionsDep,
    supplier: Annotated[str, Path(max_length=64)],
    days: Days = None,
) -> SupplierDetailOut:
    return SupplierDetailOut.model_validate(
        asdict(await service.detail(sessions, actor, supplier, days))
    )
