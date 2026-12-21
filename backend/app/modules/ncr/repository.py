"""SQL for the ncr module's own tables (tenant-scoped)."""

import uuid
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from sqlalchemy import Integer, cast, delete, func, or_, select, text, union, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.ncr.models import ContainmentTask, Ncr, NcrItem, NcrPhoto

PIECES = func.coalesce(NcrItem.qty_affected, 1)


async def lock_number_series(session: AsyncSession, key: str) -> None:
    """Serialise number allocation for one series (tenant, plant, year) until commit."""
    await session.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:k, 0))"), {"k": key})


async def last_sequence(session: AsyncSession, prefix: str) -> int:
    """Highest trailing number among NCRs numbered `prefix` + digits; 0 if none."""
    seq = func.substring(Ncr.number, len(prefix) + 1)
    result = await session.execute(
        select(func.coalesce(func.max(cast(seq, Integer)), 0)).where(
            Ncr.number.startswith(prefix, autoescape=True),
            seq.regexp_match("^[0-9]+$"),
        )
    )
    last: int = result.scalar_one()
    return last


async def insert(session: AsyncSession, ncr: Ncr) -> Ncr:
    session.add(ncr)
    await session.flush()
    await session.refresh(ncr)
    return ncr


async def newest(session: AsyncSession, plant_ids: list[uuid.UUID], limit: int) -> list[Ncr]:
    rows = await session.execute(
        select(Ncr)
        .where(Ncr.plant_id.in_(plant_ids))
        .order_by(Ncr.created_at.desc(), Ncr.number.desc())
        .limit(limit)
    )
    return list(rows.scalars())


async def count_in(session: AsyncSession, plant_id: uuid.UUID) -> int:
    n = await session.scalar(select(func.count()).select_from(Ncr).where(Ncr.plant_id == plant_id))
    return int(n or 0)


async def customers(session: AsyncSession, plant_id: uuid.UUID) -> set[str]:
    rows = await session.execute(select(Ncr.customer).where(Ncr.plant_id == plant_id).distinct())
    return {c for c in rows.scalars() if c}


async def people(session: AsyncSession, plant_id: uuid.UUID) -> list[uuid.UUID]:
    """Who raised, contained, sent, approved or closed an NCR here, or did a containment task."""
    on_ncr = (Ncr.created_by, Ncr.contained_by, Ncr.submitted_by, Ncr.approved_by, Ncr.closed_by)
    asked = [select(c).where(Ncr.plant_id == plant_id) for c in on_ncr]
    done = select(ContainmentTask.done_by).where(ContainmentTask.plant_id == plant_id)
    rows = await session.execute(union(*asked, done))
    return [who for who in rows.scalars() if who]


async def holding(session: AsyncSession, plant_id: uuid.UUID, numbers: list[str]) -> set[uuid.UUID]:
    """NCRs whose affected parts or lots are one of these numbers, or end in one (0047815)."""
    if not numbers:
        return set()
    fits = [NcrItem.serial_no.iendswith(n, autoescape=True) for n in numbers]
    rows = await session.execute(
        select(NcrItem.ncr_id).where(NcrItem.plant_id == plant_id, or_(*fits)).distinct()
    )
    return set(rows.scalars())


async def get(session: AsyncSession, ncr_id: uuid.UUID, *, lock: bool = False) -> Ncr | None:
    return await session.get(Ncr, ncr_id, with_for_update=lock)


async def add_all(session: AsyncSession, rows: list[NcrItem] | list[ContainmentTask]) -> None:
    session.add_all(rows)
    await session.flush()


async def items(session: AsyncSession, ncr_id: uuid.UUID) -> list[str]:
    rows = await session.execute(
        select(NcrItem.serial_no).where(NcrItem.ncr_id == ncr_id).order_by(NcrItem.position)
    )
    return list(rows.scalars())


async def units(session: AsyncSession, ncr_id: uuid.UUID) -> list[NcrItem]:
    rows = await session.execute(
        select(NcrItem).where(NcrItem.ncr_id == ncr_id).order_by(NcrItem.position)
    )
    return list(rows.scalars())


async def mark_traced(session: AsyncSession, ncr_id: uuid.UUID) -> None:
    """The typed serials turned up in the plant data and were traced there."""
    await session.execute(update(NcrItem).where(NcrItem.ncr_id == ncr_id).values(by_hand=False))


async def clear_items(session: AsyncSession, ncr_id: uuid.UUID) -> None:
    await session.execute(delete(NcrItem).where(NcrItem.ncr_id == ncr_id))


async def item_counts(session: AsyncSession, ncr_ids: list[uuid.UUID]) -> dict[uuid.UUID, int]:
    """Returned pieces per NCR: a serial is one, a lot is the pieces that came back from it."""
    rows = await session.execute(
        select(NcrItem.ncr_id, func.sum(PIECES))
        .where(NcrItem.ncr_id.in_(ncr_ids))
        .group_by(NcrItem.ncr_id)
    )
    return {r[0]: int(r[1]) for r in rows}


async def tasks(session: AsyncSession, ncr_id: uuid.UUID) -> list[ContainmentTask]:
    rows = await session.execute(
        select(ContainmentTask)
        .where(ContainmentTask.ncr_id == ncr_id)
        .order_by(ContainmentTask.position)
    )
    return list(rows.scalars())


async def get_task(session: AsyncSession, task_id: uuid.UUID) -> ContainmentTask | None:
    return await session.get(ContainmentTask, task_id, with_for_update=True)


async def floor_tasks(
    session: AsyncSession, plant_ids: list[uuid.UUID], limit: int
) -> list[tuple[ContainmentTask, Ncr]]:
    """Open tasks first (oldest NCR first), then the latest done ones."""
    rows = await session.execute(
        select(ContainmentTask, Ncr)
        .join(Ncr, Ncr.id == ContainmentTask.ncr_id)
        .where(ContainmentTask.plant_id.in_(plant_ids), ContainmentTask.kind == "sort")
        .order_by(
            (ContainmentTask.status == "done").asc(),
            ContainmentTask.done_at.desc().nulls_last(),
            Ncr.contained_at.asc(),
            ContainmentTask.position,
        )
        .limit(limit)
    )
    return [(r[0], r[1]) for r in rows]


async def photos(session: AsyncSession, ncr_id: uuid.UUID) -> list[NcrPhoto]:
    rows = await session.execute(
        select(NcrPhoto)
        .where(NcrPhoto.ncr_id == ncr_id)
        .order_by(NcrPhoto.section, NcrPhoto.created_at, NcrPhoto.id)
    )
    return list(rows.scalars())


async def get_photo(session: AsyncSession, photo_id: uuid.UUID) -> NcrPhoto | None:
    return await session.get(NcrPhoto, photo_id)


async def add_photo(session: AsyncSession, photo: NcrPhoto) -> None:
    session.add(photo)
    await session.flush()


async def delete_photo(session: AsyncSession, photo: NcrPhoto) -> None:
    await session.delete(photo)
    await session.flush()


async def late_8ds(session: AsyncSession, plant_id: uuid.UUID, today: date) -> list[Ncr]:
    """NCRs whose 8D isn't approved though the customer's date has passed."""
    rows = await session.execute(
        select(Ncr).where(
            Ncr.plant_id == plant_id,
            Ncr.due_on < today,
            Ncr.status.not_in(("approved", "closed")),
        )
    )
    return list(rows.scalars())


async def by_ids(session: AsyncSession, ids: list[uuid.UUID]) -> list[Ncr]:
    return list((await session.execute(select(Ncr).where(Ncr.id.in_(ids)))).scalars())


# ---- Pulse (Quality Intelligence dashboard) -------------------------------------------------


@dataclass(frozen=True, slots=True)
class PulseRows:
    open: int
    not_contained: int
    complaints_30d: int
    created: list[datetime]  # created_at of NCRs raised in the last 8 weeks
    closed: list[tuple[datetime, datetime]]  # (created_at, closed_at), closed in the last 90 days
    to_sort: list[tuple[str, int]]  # (NCR number, open sort parts), most first
    escaped_items_30d: int


async def pulse_rows(session: AsyncSession, plant_ids: list[uuid.UUID], now: datetime) -> PulseRows:
    """Raw numbers behind GET /ncrs/pulse, for the given plants. Read-only."""
    in_plants = Ncr.plant_id.in_(plant_ids)
    open_ = Ncr.status != "closed"
    weeks_from = now - timedelta(weeks=8)
    counts = (
        await session.execute(
            select(
                func.count().filter(open_),
                func.count().filter(Ncr.status.in_(("draft", "investigating"))),
                func.count().filter(
                    Ncr.customer.is_not(None), Ncr.created_at >= now - timedelta(days=30)
                ),
            ).where(in_plants)
        )
    ).one()
    created = (
        await session.execute(select(Ncr.created_at).where(in_plants, Ncr.created_at >= weeks_from))
    ).scalars()
    closed = (
        await session.execute(
            select(Ncr.created_at, Ncr.closed_at).where(
                in_plants, Ncr.closed_at.is_not(None), Ncr.closed_at >= now - timedelta(days=90)
            )
        )
    ).all()
    to_sort = (
        await session.execute(
            select(Ncr.number, func.sum(ContainmentTask.parts))
            .join(ContainmentTask, ContainmentTask.ncr_id == Ncr.id)
            .where(
                in_plants, open_, ContainmentTask.kind == "sort", ContainmentTask.status == "open"
            )
            .group_by(Ncr.number)
            .order_by(func.sum(ContainmentTask.parts).desc(), Ncr.number)
        )
    ).all()
    escaped = (
        await session.execute(
            select(func.coalesce(func.sum(PIECES), 0))
            .join(Ncr, Ncr.id == NcrItem.ncr_id)
            .where(in_plants, Ncr.customer.is_not(None), Ncr.created_at >= now - timedelta(days=30))
        )
    ).scalar_one()
    return PulseRows(
        open=int(counts[0]),
        not_contained=int(counts[1]),
        complaints_30d=int(counts[2]),
        created=list(created),
        closed=[(c, d) for c, d in closed if d is not None],
        to_sort=[(n, int(p)) for n, p in to_sort],
        escaped_items_30d=int(escaped),
    )


async def with_supplier(
    session: AsyncSession, plant_ids: list[uuid.UUID], since: datetime | None
) -> list[Ncr]:
    """NCRs with a supplier marked as the cause, newest first."""
    q = select(Ncr).where(Ncr.plant_id.in_(plant_ids), Ncr.supplier_code.is_not(None))
    if since is not None:
        q = q.where(Ncr.created_at >= since)
    return list((await session.execute(q.order_by(Ncr.created_at.desc()))).scalars())
