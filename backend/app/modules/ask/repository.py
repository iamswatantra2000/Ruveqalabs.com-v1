"""SQL for the ask module's own tables (tenant-scoped). Every query names the person: the
tenant's rules stop other companies, and this stops colleagues."""

import uuid
from collections.abc import Sequence
from typing import Any

from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.ask.models import AskChat, AskTurn

KEPT = 50  # the newest chats, listed


async def open_chat(
    s: AsyncSession, chat_id: uuid.UUID, *, tenant_id: uuid.UUID, plant_id: uuid.UUID,
    user_id: uuid.UUID, title: str,
) -> str | None:  # fmt: skip
    """Starts the chat, or marks it as used now. Its title, or None: that id is
    someone else's chat."""
    await s.execute(
        insert(AskChat)
        .values(id=chat_id, tenant_id=tenant_id, plant_id=plant_id, user_id=user_id, title=title)
        .on_conflict_do_nothing()
    )
    mine = await s.execute(
        update(AskChat)
        .where(AskChat.id == chat_id, AskChat.user_id == user_id, AskChat.plant_id == plant_id)
        .values(updated_at=func.now())
        .returning(AskChat.title)
    )
    return mine.scalar_one_or_none()


async def rename(s: AsyncSession, chat_id: uuid.UUID, title: str) -> None:
    await s.execute(update(AskChat).where(AskChat.id == chat_id).values(title=title))


async def save_turn(s: AsyncSession, **turn: Any) -> None:
    """A question asked again ("Try again") takes the place of the first try."""
    put = insert(AskTurn).values(**turn)
    new = {k: put.excluded[k] for k in ("text", "outcome", "read", "answer")}
    await s.execute(put.on_conflict_do_update(index_elements=["chat_id", "n"], set_=new))


async def chats(s: AsyncSession, plant_id: uuid.UUID, user_id: uuid.UUID) -> Sequence[AskChat]:
    rows = await s.execute(
        select(AskChat)
        .where(AskChat.plant_id == plant_id, AskChat.user_id == user_id)
        .order_by(AskChat.updated_at.desc(), AskChat.id)
        .limit(KEPT)
    )
    return rows.scalars().all()


async def turns(s: AsyncSession, chat_id: uuid.UUID, user_id: uuid.UUID) -> Sequence[AskTurn]:
    rows = await s.execute(
        select(AskTurn)
        .join(AskChat, AskChat.id == AskTurn.chat_id)
        .where(AskChat.id == chat_id, AskChat.user_id == user_id)
        .order_by(AskTurn.n)
    )
    return rows.scalars().all()


async def delete_chat(s: AsyncSession, chat_id: uuid.UUID, user_id: uuid.UUID) -> bool:
    gone = await s.execute(
        delete(AskChat)
        .where(AskChat.id == chat_id, AskChat.user_id == user_id)
        .returning(AskChat.id)
    )
    return gone.scalar_one_or_none() is not None
