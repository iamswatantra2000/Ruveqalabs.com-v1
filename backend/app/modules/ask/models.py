"""Tables owned by the ask module."""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKeyConstraint,
    Index,
    Integer,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_types import tenant_id_col, uuid_pk


class AskChat(Base):
    """One person's chat with the Quality agent in one plant. Only they can open it."""

    __tablename__ = "ask_chats"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id"),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
        ForeignKeyConstraint(
            ["tenant_id", "user_id"], ["users.tenant_id", "users.id"], ondelete="CASCADE"
        ),
        Index("ix_ask_chats_user_id_plant_id_updated_at", "user_id", "plant_id", "updated_at"),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)  # the first thing asked
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class AskTurn(Base):
    """One question of a chat, how it was read, and the answer as it was given then."""

    __tablename__ = "ask_turns"
    __table_args__ = (
        UniqueConstraint("chat_id", "n"),
        CheckConstraint("outcome IN ('done', 'need', 'cant')", name="outcome"),
        ForeignKeyConstraint(
            ["tenant_id", "chat_id"], ["ask_chats.tenant_id", "ask_chats.id"], ondelete="CASCADE"
        ),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    chat_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    n: Mapped[int] = mapped_column(Integer, nullable=False)  # its place in the chat
    text: Mapped[str] = mapped_column(Text, nullable=False)
    outcome: Mapped[str] = mapped_column(Text, nullable=False)
    read: Mapped[dict[str, Any] | None] = mapped_column(JSONB)  # question, value, from, to, need
    answer: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
