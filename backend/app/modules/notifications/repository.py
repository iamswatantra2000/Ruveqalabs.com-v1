"""SQL for the notifications module's own tables (tenant-scoped)."""

import uuid
from datetime import date, datetime
from typing import Any

from sqlalchemy import delete, func, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.notifications.models import DriftEmail, DriftEmailOff, Reminder


async def lock_action(session: AsyncSession, action_id: uuid.UUID) -> None:
    """One reminder of an action at a time, until commit: a second run waits, then sees it."""
    await session.execute(
        text("SELECT pg_advisory_xact_lock(hashtextextended(:k, 0))"), {"k": f"remind:{action_id}"}
    )


async def get(
    session: AsyncSession, action_id: uuid.UUID, due_on: date, round_: int
) -> Reminder | None:
    rows = await session.execute(
        select(Reminder).where(
            Reminder.action_id == action_id, Reminder.due_on == due_on, Reminder.round == round_
        )
    )
    return rows.scalar_one_or_none()


async def last_sent(
    session: AsyncSession, action_ids: list[uuid.UUID]
) -> dict[uuid.UUID, datetime]:
    rows = await session.execute(
        select(Reminder.action_id, func.max(Reminder.tried_at))
        .where(Reminder.action_id.in_(action_ids), Reminder.status == "sent")
        .group_by(Reminder.action_id)
    )
    return {a: at for a, at in rows.all()}


async def told(
    session: AsyncSession, warning_ids: list[uuid.UUID]
) -> set[tuple[uuid.UUID, uuid.UUID]]:
    """(warning, person) pairs whose email went out."""
    rows = await session.execute(
        select(DriftEmail.warning_id, DriftEmail.user_id).where(
            DriftEmail.warning_id.in_(warning_ids), DriftEmail.status == "sent"
        )
    )
    return {(w, u) for w, u in rows.all()}


async def save_told(session: AsyncSession, rows: list[dict[str, Any]]) -> None:
    new = insert(DriftEmail).values(rows)
    await session.execute(
        new.on_conflict_do_update(
            index_elements=["warning_id", "user_id"],
            set_={c: new.excluded[c] for c in ("status", "error", "tried_at")},
        )
    )


async def drift_off(session: AsyncSession, user_ids: list[uuid.UUID]) -> set[uuid.UUID]:
    rows = await session.execute(
        select(DriftEmailOff.user_id).where(DriftEmailOff.user_id.in_(user_ids))
    )
    return set(rows.scalars())


async def set_drift_off(
    session: AsyncSession, tenant_id: uuid.UUID, user_id: uuid.UUID, off: bool
) -> None:
    if off:
        row = insert(DriftEmailOff).values(tenant_id=tenant_id, user_id=user_id)
        await session.execute(row.on_conflict_do_nothing())
    else:
        await session.execute(delete(DriftEmailOff).where(DriftEmailOff.user_id == user_id))
