"""SQL for the notifications module's own tables (tenant-scoped)."""

import uuid
from datetime import date, datetime

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.notifications.models import Reminder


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
