"""Tables owned by the ncr module."""

import uuid
from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKeyConstraint,
    Index,
    Integer,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_types import created_at_col, tenant_id_col, updated_at_col, uuid_pk


class Ncr(Base):
    """Non-conformance report. Status transitions are decided only by the NCR state machine."""

    __tablename__ = "ncrs"
    __table_args__ = (
        UniqueConstraint("tenant_id", "number"),
        UniqueConstraint("tenant_id", "id"),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
        ForeignKeyConstraint(["tenant_id", "created_by"], ["users.tenant_id", "users.id"]),
        ForeignKeyConstraint(["tenant_id", "contained_by"], ["users.tenant_id", "users.id"]),
        ForeignKeyConstraint(["tenant_id", "submitted_by"], ["users.tenant_id", "users.id"]),
        ForeignKeyConstraint(["tenant_id", "approved_by"], ["users.tenant_id", "users.id"]),
        ForeignKeyConstraint(["tenant_id", "closed_by"], ["users.tenant_id", "users.id"]),
        Index(
            "ix_ncrs_supplier",
            "tenant_id",
            "plant_id",
            "supplier_code",
            postgresql_where=text("supplier_code IS NOT NULL"),
        ),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    number: Mapped[str] = mapped_column(Text, nullable=False)  # e.g. NCR-MNS-2026-014
    title: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="draft")
    customer: Mapped[str | None] = mapped_column(Text)
    complaint_ref: Mapped[str | None] = mapped_column(Text)
    part_no: Mapped[str | None] = mapped_column(Text)
    line: Mapped[str | None] = mapped_column(Text)
    defect_code: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    due_on: Mapped[date | None] = mapped_column(Date)  # when the customer wants the 8D
    # The supplier an engineer marked as the cause (docs/plans/supplier-quality.md). Never set
    # by code: the app only suggests suppliers from the lots in the NCR's parts.
    supplier_code: Mapped[str | None] = mapped_column(Text)
    # The confirmed suspect range and its counts, frozen at confirmation so a later import
    # can't change what was blocked.
    containment: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    contained_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    contained_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Find cause: the ranked factors, frozen when computed, plus the QE's confirm/dismiss.
    findings: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    # The 8D report: {"D1": {"text", "source", "citations", "model"}, ...}.
    report: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    submitted_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    review_note: Mapped[str | None] = mapped_column(Text)  # why the approver returned it
    approved_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    closed_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    created_at: Mapped[datetime] = created_at_col()
    updated_at: Mapped[datetime] = updated_at_col()


class NcrItem(Base):
    """A serial or a lot the customer or the plant reported as defective on this NCR.

    `serial_no` holds either; `unit_kind` says which (ADR-014). `by_hand`: typed for a plant
    whose data doesn't hold the number, so nothing about it was checked."""

    __tablename__ = "ncr_items"
    __table_args__ = (
        UniqueConstraint("ncr_id", "serial_no"),
        CheckConstraint("unit_kind IN ('serial', 'lot')", name="unit_kind"),
        CheckConstraint("qty_affected > 0", name="qty_affected"),
        ForeignKeyConstraint(
            ["tenant_id", "ncr_id"], ["ncrs.tenant_id", "ncrs.id"], ondelete="CASCADE"
        ),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    ncr_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    serial_no: Mapped[str] = mapped_column(Text, nullable=False)
    unit_kind: Mapped[str] = mapped_column(Text, nullable=False, server_default="serial")
    qty_affected: Mapped[int | None] = mapped_column(Integer)  # pieces back from a lot
    by_hand: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))


class NcrPhoto(Base):
    """A photo in one section of the 8D. The picture itself is in object storage, saved again
    as a plain JPEG (ncr/photos.py), so it holds no location or camera data."""

    __tablename__ = "ncr_photos"
    __table_args__ = (
        CheckConstraint("section IN ('D2', 'D3', 'D4', 'D6')", name="section"),
        ForeignKeyConstraint(
            ["tenant_id", "ncr_id"], ["ncrs.tenant_id", "ncrs.id"], ondelete="CASCADE"
        ),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
        ForeignKeyConstraint(["tenant_id", "added_by"], ["users.tenant_id", "users.id"]),
        Index("ix_ncr_photos_ncr_id", "ncr_id"),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    ncr_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    section: Mapped[str] = mapped_column(Text, nullable=False)
    caption: Mapped[str] = mapped_column(Text, nullable=False)
    storage_key: Mapped[str] = mapped_column(Text, nullable=False)
    width: Mapped[int] = mapped_column(Integer, nullable=False)
    height: Mapped[int] = mapped_column(Integer, nullable=False)
    added_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    created_at: Mapped[datetime] = created_at_col()


class ContainmentTask(Base):
    """D3 work created when the suspect range is confirmed: sort a location, or tell the
    customer. Ticked on the floor tablet or in the workspace."""

    __tablename__ = "containment_tasks"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "ncr_id"], ["ncrs.tenant_id", "ncrs.id"], ondelete="CASCADE"
        ),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
        ForeignKeyConstraint(["tenant_id", "done_by"], ["users.tenant_id", "users.id"]),
        Index("ix_containment_tasks_plant_status", "tenant_id", "plant_id", "status"),
        Index("ix_containment_tasks_ncr_id", "ncr_id"),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    ncr_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    kind: Mapped[str] = mapped_column(Text, nullable=False)  # sort | customer
    location: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    parts: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="open")  # open | done
    done_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    done_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at_col()
