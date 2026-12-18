"""Tables owned by the capa module."""

import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKeyConstraint, Index, Integer, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_types import created_at_col, tenant_id_col, uuid_pk


class CapaAction(Base):
    """A corrective or preventive action on an NCR's 8D (D5-D7): what, who, by when, done.
    Owners are named people (free text) because many owners (toolroom, supplier) have no login."""

    __tablename__ = "capa_actions"
    __table_args__ = (
        UniqueConstraint("tenant_id", "id"),
        ForeignKeyConstraint(
            ["tenant_id", "ncr_id"], ["ncrs.tenant_id", "ncrs.id"], ondelete="CASCADE"
        ),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
        ForeignKeyConstraint(["tenant_id", "created_by"], ["users.tenant_id", "users.id"]),
        ForeignKeyConstraint(["tenant_id", "done_by"], ["users.tenant_id", "users.id"]),
        Index("ix_capa_actions_ncr_id", "ncr_id"),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    ncr_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    kind: Mapped[str] = mapped_column(Text, nullable=False)  # corrective | preventive
    title: Mapped[str] = mapped_column(Text, nullable=False)
    owner: Mapped[str] = mapped_column(Text, nullable=False)
    owner_email: Mapped[str | None] = mapped_column(Text)  # where reminders go
    due_on: Mapped[date] = mapped_column(Date, nullable=False)
    check: Mapped[str | None] = mapped_column(Text)  # D6 plan: how we'll know it worked
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="open")  # open | done
    evidence: Mapped[str | None] = mapped_column(Text)  # how it was checked, when done
    done_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    done_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    created_at: Mapped[datetime] = created_at_col()
