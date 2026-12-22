"""SQL for the studio module's own tables (tenant-scoped; callers pass a tenant transaction)."""

import uuid
from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import distinct_on, insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import undefer

from app.modules.studio.models import StudioPartSet, StudioPerson, StudioProcess, StudioVersion

P, V = StudioProcess, StudioVersion


async def process_for(
    session: AsyncSession, tenant_id: uuid.UUID, plant_id: uuid.UUID, line: str, station: str
) -> uuid.UUID:
    """The station's process, made if this is its first file. Safe when two files arrive at once."""
    await session.execute(
        insert(P)
        .values(tenant_id=tenant_id, plant_id=plant_id, line=line, station=station)
        .on_conflict_do_nothing()
    )
    rows = await session.execute(
        select(P.id).where(P.plant_id == plant_id, P.line == line, P.station == station)
    )
    return rows.scalar_one()


async def add_version(session: AsyncSession, **values: object) -> uuid.UUID | None:
    """The new version's id, or None when this process already has the same one."""
    rows = await session.execute(
        insert(V)
        .values(**values)
        .on_conflict_do_nothing(index_elements=["process_id", "fingerprint"])
        .returning(V.id)
    )
    return rows.scalar_one_or_none()


_NEWEST = (V.number.desc(), V.created_at.desc(), V.id)


async def newest(
    session: AsyncSession, plant_ids: Sequence[uuid.UUID]
) -> list[tuple[StudioProcess, StudioVersion]]:
    """Each process with its highest version, in line and station order."""
    rows = await session.execute(
        select(P, V)
        .join(V, V.process_id == P.id)
        .where(P.plant_id.in_(plant_ids))
        .ext(distinct_on(P.plant_id, P.line, P.station))
        .order_by(P.plant_id, P.line, P.station, *_NEWEST)
    )
    return [(p, v) for p, v in rows.all()]


async def version_counts(
    session: AsyncSession, plant_ids: Sequence[uuid.UUID]
) -> dict[uuid.UUID, int]:
    rows = await session.execute(
        select(V.process_id, func.count()).where(V.plant_id.in_(plant_ids)).group_by(V.process_id)
    )
    return {p: n for p, n in rows.all()}


async def process(
    session: AsyncSession, plant_ids: Sequence[uuid.UUID], process_id: uuid.UUID
) -> StudioProcess | None:
    rows = await session.execute(select(P).where(P.id == process_id, P.plant_id.in_(plant_ids)))
    return rows.scalar_one_or_none()


async def versions(session: AsyncSession, process_id: uuid.UUID) -> list[StudioVersion]:
    """Highest version first."""
    rows = await session.execute(select(V).where(V.process_id == process_id).order_by(*_NEWEST))
    return list(rows.scalars())


async def welcomed(session: AsyncSession, user_id: uuid.UUID) -> bool:
    rows = await session.execute(select(StudioPerson.id).where(StudioPerson.user_id == user_id))
    return rows.scalar_one_or_none() is not None


async def set_welcomed(session: AsyncSession, tenant_id: uuid.UUID, user_id: uuid.UUID) -> None:
    """Safe to call twice: the first time counts."""
    await session.execute(
        insert(StudioPerson).values(tenant_id=tenant_id, user_id=user_id).on_conflict_do_nothing()
    )


async def add_part_set(session: AsyncSession, **values: object) -> None:
    """The same file again only becomes the newest one."""
    row = insert(StudioPartSet).values(**values)
    await session.execute(
        row.on_conflict_do_update(
            index_elements=["process_id", "fingerprint"],
            set_={"loaded_at": func.now(), "file_name": row.excluded.file_name},
        )
    )


async def part_set(
    session: AsyncSession, process_id: uuid.UUID, *, data: bool = False
) -> StudioPartSet | None:
    q = (
        select(StudioPartSet)
        .where(StudioPartSet.process_id == process_id)
        .order_by(StudioPartSet.loaded_at.desc(), StudioPartSet.id)
        .limit(1)
    )
    rows = await session.execute(q.options(undefer(StudioPartSet.data)) if data else q)
    return rows.scalar_one_or_none()
