"""Tables owned by the notifications module."""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKeyConstraint,
    Integer,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_types import tenant_id_col, uuid_pk


class Reminder(Base):
    """One email about one late action. `round` 0 is the first day it was late, then one a
    week; the unique key is what stops a second run from sending the same one again."""

    __tablename__ = "reminders"
    __table_args__ = (
        UniqueConstraint("action_id", "due_on", "round"),
        CheckConstraint("status IN ('sent', 'failed')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "action_id"],
            ["capa_actions.tenant_id", "capa_actions.id"],
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    action_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    due_on: Mapped[date] = mapped_column(Date, nullable=False)
    round: Mapped[int] = mapped_column(Integer, nullable=False)
    email: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)
    error: Mapped[str | None] = mapped_column(Text)  # what the mail server said
    tried_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class DriftEmail(Base):
    """One person told about one drift warning; the unique key stops a second email."""

    __tablename__ = "drift_emails"
    __table_args__ = (
        UniqueConstraint("warning_id", "user_id"),
        CheckConstraint("status IN ('sent', 'failed')", name="status"),
        ForeignKeyConstraint(
            ["tenant_id", "warning_id"],
            ["drift_warnings.tenant_id", "drift_warnings.id"],
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(["tenant_id", "user_id"], ["users.tenant_id", "users.id"]),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    warning_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)
    error: Mapped[str | None] = mapped_column(Text)
    tried_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class DriftEmailOff(Base):
    """People who switched drift emails off. No row: they get them."""

    __tablename__ = "drift_email_off"
    __table_args__ = (
        UniqueConstraint("tenant_id", "user_id"),
        ForeignKeyConstraint(["tenant_id", "user_id"], ["users.tenant_id", "users.id"]),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
