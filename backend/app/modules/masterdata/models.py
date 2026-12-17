"""Tables owned by the masterdata module: what one plant's own words and limits mean (ADR-015)."""

import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, Double, ForeignKeyConstraint, Index, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_types import tenant_id_col, updated_at_col, uuid_pk


def _plant_fk() -> ForeignKeyConstraint:
    return ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"])


class DefectCode(Base):
    __tablename__ = "defect_codes"
    __table_args__ = (UniqueConstraint("plant_id", "code"), _plant_fk())

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    code: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    # Other ways files write it, lower case: "cracked".
    words: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, server_default="{}")
    updated_at: Mapped[datetime] = updated_at_col()


class ProcessLimit(Base):
    __tablename__ = "process_limits"
    __table_args__ = (
        CheckConstraint(
            "coalesce(low, high) IS NOT NULL AND coalesce(low <= high, true)", name="low_high"
        ),
        Index("ix_process_limits_plant_id", "plant_id"),
        _plant_fk(),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    part_no: Mapped[str] = mapped_column(Text, nullable=False)
    station: Mapped[str] = mapped_column(Text, nullable=False)
    parameter: Mapped[str] = mapped_column(Text, nullable=False)
    unit: Mapped[str | None] = mapped_column(Text)
    low: Mapped[float | None] = mapped_column(Double)
    high: Mapped[float | None] = mapped_column(Double)
    updated_at: Mapped[datetime] = updated_at_col()


class StockLocation(Base):
    __tablename__ = "stock_locations"
    __table_args__ = (
        CheckConstraint("meaning IN ('stock', 'customer', 'scrapped')", name="meaning"),
        UniqueConstraint("plant_id", "name"),
        _plant_fk(),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    meaning: Mapped[str] = mapped_column(Text, nullable=False)
    updated_at: Mapped[datetime] = updated_at_col()
