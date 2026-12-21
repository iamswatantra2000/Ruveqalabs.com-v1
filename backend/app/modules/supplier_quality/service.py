"""Public interface of the supplier_quality module; the only thing other modules may import.

No tables of its own and no AI: it counts, per supplier, the parts built with its lots
(mesdata) and the NCRs a person marked as caused by it (ncr). The app never decides blame.
PPM = pieces reported on supplier-cause NCRs / pieces built with the supplier's lots x 1,000,000.
"""

import uuid
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from statistics import median

from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.modules.audit import service as audit
from app.modules.identity.service import Actor, context_of
from app.modules.mesdata import service as mesdata
from app.modules.ncr import service as ncrs
from app.modules.tenancy import service as tenancy

PERIODS = (30, 90, 365)  # days; None means all the data

NOT_FOUND = AppError(404, "supplier_not_found", "No parts or NCRs of this supplier here.")


@dataclass(frozen=True, slots=True)
class SupplierRow:
    supplier: str
    lots: int
    parts_built: int  # 0: no material of theirs in the period ("no material used")
    ncrs_open: int
    ncrs_closed: int
    parts_reported: int
    ppm: float | None  # None when nothing was built with their material
    median_days_to_close: float | None


@dataclass(frozen=True, slots=True)
class NcrLine:
    id: uuid.UUID
    number: str
    title: str
    status: str
    plant_code: str
    created_at: datetime
    closed_at: datetime | None
    parts_reported: int


@dataclass(frozen=True, slots=True)
class Overview:
    days: int | None
    since: datetime | None
    suppliers: list[SupplierRow]  # worst PPM first; no-material rows last


@dataclass(frozen=True, slots=True)
class Detail:
    days: int | None
    row: SupplierRow
    ncrs: list[NcrLine]


def _since(days: int | None, now: datetime) -> datetime | None:
    if days is not None and days not in PERIODS:
        raise AppError(422, "bad_period", "Choose 30, 90 or 365 days, or all the data.")
    return now - timedelta(days=days) if days else None


def _row(sup: str, lots: int, built: int, found: list[ncrs.SupplierNcr]) -> SupplierRow:
    reported = sum(n.parts_reported for n in found)
    closed = [n for n in found if n.status == "closed" and n.closed_at]
    days = [(n.closed_at - n.created_at).total_seconds() / 86400 for n in closed if n.closed_at]
    return SupplierRow(
        sup,
        lots,
        built,
        len(found) - len(closed),
        len(closed),
        reported,
        round(reported / built * 1_000_000, 1) if built else None,
        round(median(days), 1) if days else None,
    )


async def _gather(
    sessions: Sessions, actor: Actor, days: int | None
) -> tuple[dict[str, SupplierRow], dict[str, list[ncrs.SupplierNcr]], dict[uuid.UUID, str]]:
    since = _since(days, datetime.now(UTC))
    ids = list(actor.plant_ids)
    lots: dict[str, int] = defaultdict(int)
    built: dict[str, int] = defaultdict(int)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        for plant_id in ids:
            for u in await mesdata.supplier_use(s, plant_id, since):
                lots[u.supplier] += u.lots
                built[u.supplier] += u.parts_built
        by_sup: dict[str, list[ncrs.SupplierNcr]] = defaultdict(list)
        for n in await ncrs.supplier_ncrs(s, ids, since):
            by_sup[n.supplier_code].append(n)
        codes = {p.id: p.code for p in await tenancy.plants(s, ids)}
    rows = {
        sup: _row(sup, lots.get(sup, 0), built.get(sup, 0), by_sup.get(sup, []))
        for sup in sorted(set(built) | set(by_sup))
    }
    return rows, by_sup, codes


def _order(row: SupplierRow) -> tuple[bool, float, str]:
    return (row.ppm is None, -(row.ppm or 0.0), row.supplier)


async def overview(sessions: Sessions, actor: Actor, days: int | None) -> Overview:
    rows, _, _ = await _gather(sessions, actor, days)
    since = _since(days, datetime.now(UTC))
    return Overview(days, since, sorted(rows.values(), key=_order))


async def detail(sessions: Sessions, actor: Actor, supplier: str, days: int | None) -> Detail:
    rows, by_sup, codes = await _gather(sessions, actor, days)
    row = rows.get(supplier.strip())
    if row is None:
        raise NOT_FOUND
    lines = [
        NcrLine(
            n.id, n.number, n.title, n.status, codes.get(n.plant_id, ""),
            n.created_at, n.closed_at, n.parts_reported,
        )
        for n in by_sup.get(row.supplier, [])
    ]  # fmt: skip
    return Detail(days, row, lines)


async def download(
    sessions: Sessions, actor: Actor, days: int | None, *, ip: str | None
) -> list[SupplierRow]:
    """The list for a CSV. Every download is in the audit trail (Elena's condition)."""
    found = await overview(sessions, actor, days)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            action="supplier_quality.downloaded",
            entity_type="supplier_quality",
            actor_type="user",
            actor_id=actor.user_id,
            data={"days": days, "rows": len(found.suppliers)},
            ip=ip,
        )
    return found.suppliers
