"""Tables owned by the drift module."""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Double,
    ForeignKeyConstraint,
    Index,
    Integer,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_types import created_at_col, tenant_id_col, uuid_pk


def _at(nullable: bool = True) -> Any:
    return mapped_column(DateTime(timezone=True), nullable=nullable)


class DriftCheck(Base):
    """One row per plant: whether its data still has to be checked. Written in the same
    transaction that changes the data, so a restart can't lose a check."""

    __tablename__ = "drift_checks"
    __table_args__ = (
        UniqueConstraint("tenant_id", "plant_id"),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    waiting: Mapped[bool] = mapped_column(Boolean, nullable=False)
    tried_at: Mapped[datetime | None] = _at()
    done_at: Mapped[datetime | None] = _at()
    newest_at: Mapped[datetime | None] = _at()  # the newest measurement that was looked at
    watched: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    learning: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")


class DriftWarning(Base):
    """One drift of one measurement. The next check updates it; it never makes a second one."""

    __tablename__ = "drift_warnings"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id"),
        CheckConstraint("kind IN ('jump', 'creep')", name="kind"),
        CheckConstraint("status IN ('open', 'checked', 'removed')", name="status"),
        CheckConstraint(
            "(status = 'checked') = (checked_at IS NOT NULL AND checked_by IS NOT NULL)",
            name="checked",
        ),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
        ForeignKeyConstraint(["tenant_id", "checked_by"], ["users.tenant_id", "users.id"]),
        ForeignKeyConstraint(["tenant_id", "ncr_id"], ["ncrs.tenant_id", "ncrs.id"]),
        Index("ix_drift_warnings_plant_status", "tenant_id", "plant_id", "status"),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    line: Mapped[str] = mapped_column(Text, nullable=False)
    station: Mapped[str] = mapped_column(Text, nullable=False)
    equipment_id: Mapped[str | None] = mapped_column(Text)
    parameter: Mapped[str] = mapped_column(Text, nullable=False)
    unit: Mapped[str | None] = mapped_column(Text)
    part_no: Mapped[str | None] = mapped_column(Text)
    kind: Mapped[str] = mapped_column(Text, nullable=False)
    after_change: Mapped[bool] = mapped_column(Boolean, nullable=False)
    settled: Mapped[bool] = mapped_column(Boolean, nullable=False)  # its level is the normal now
    started_at: Mapped[datetime] = _at(nullable=False)
    found_at: Mapped[datetime] = _at(nullable=False)
    last_at: Mapped[datetime] = _at(nullable=False)
    ended_at: Mapped[datetime | None] = _at()  # a later tool change or check started afresh
    normal: Mapped[float] = mapped_column(Double, nullable=False)
    now: Mapped[float] = mapped_column(Double, nullable=False)
    low: Mapped[float | None] = mapped_column(Double)
    high: Mapped[float | None] = mapped_column(Double)
    parts: Mapped[int] = mapped_column(Integer, nullable=False)  # measured since it started
    outside: Mapped[int] = mapped_column(Integer, nullable=False)  # of them, outside the limits
    changes: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, nullable=False)
    chart: Mapped[list[list[Any]]] = mapped_column(JSONB, nullable=False)  # [time, average]
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="open")
    created_at: Mapped[datetime] = created_at_col()
    checked_at: Mapped[datetime | None] = _at()
    checked_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    reason: Mapped[str | None] = mapped_column(Text)
    ncr_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
