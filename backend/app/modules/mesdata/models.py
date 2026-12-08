"""Tables owned by the mesdata module: the plant's MES records, append-only, one row per fact.

Every row carries tenant_id + plant_id (RLS), the import job that loaded it (rollback deletes by
it) and the Excel row it came from (source_row), so an 8D can cite "row 4,118 of IMP-0047".
Timestamps are UTC. Slice 1 creates the five tables the plant workbook feeds; change_log and
operator_certification arrive with their files in Slice 3. Monthly partitions wait for a pilot
whose volume needs them (the demo week is ~120k rows).
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    Double,
    ForeignKeyConstraint,
    Identity,
    Index,
    Integer,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_types import tenant_id_col


def _fks(table: str) -> tuple[ForeignKeyConstraint, ForeignKeyConstraint, Index, Index]:
    return (
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
        ForeignKeyConstraint(
            ["tenant_id", "import_job_id"], ["import_jobs.tenant_id", "import_jobs.id"]
        ),
        Index(f"ix_{table}_import_job_id", "import_job_id"),
        Index(f"ix_{table}_plant_serial", "tenant_id", "plant_id", "serial_no"),
    )


def _id() -> Mapped[int]:
    return mapped_column(BigInteger, Identity(always=True), primary_key=True)


def _uuid() -> Mapped[uuid.UUID]:
    return mapped_column(UUID(as_uuid=True), nullable=False)


def _ts(nullable: bool = False) -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), nullable=nullable)


class ProductionEvent(Base):
    """A part passing a station (`station_pass`), finishing the line (`completed`) or leaving
    the plant (`dispatched`, station SHIP)."""

    __tablename__ = "production_events"
    __table_args__ = _fks("production_events")

    id: Mapped[int] = _id()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = _uuid()
    import_job_id: Mapped[uuid.UUID] = _uuid()
    source_row: Mapped[int] = mapped_column(Integer, nullable=False)
    line: Mapped[str] = mapped_column(Text, nullable=False)
    station: Mapped[str] = mapped_column(Text, nullable=False)
    serial_no: Mapped[str] = mapped_column(Text, nullable=False)
    event_type: Mapped[str] = mapped_column(Text, nullable=False)
    ts: Mapped[datetime] = _ts()
    part_no: Mapped[str | None] = mapped_column(Text)
    part_rev: Mapped[str | None] = mapped_column(Text)
    work_order: Mapped[str | None] = mapped_column(Text)
    result: Mapped[str | None] = mapped_column(Text)
    tool_id: Mapped[str | None] = mapped_column(Text)
    operator_id: Mapped[str | None] = mapped_column(Text)
    ref: Mapped[str | None] = mapped_column(Text)
    location: Mapped[str | None] = mapped_column(Text)


class ProcessParameter(Base):
    """One measured value per part, station and parameter (long format), with its limits."""

    __tablename__ = "process_parameters"
    __table_args__ = _fks("process_parameters")

    id: Mapped[int] = _id()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = _uuid()
    import_job_id: Mapped[uuid.UUID] = _uuid()
    source_row: Mapped[int] = mapped_column(Integer, nullable=False)
    line: Mapped[str] = mapped_column(Text, nullable=False)
    station: Mapped[str] = mapped_column(Text, nullable=False)
    serial_no: Mapped[str] = mapped_column(Text, nullable=False)
    ts: Mapped[datetime] = _ts()
    parameter: Mapped[str] = mapped_column(Text, nullable=False)
    value: Mapped[float] = mapped_column(Double, nullable=False)
    unit: Mapped[str | None] = mapped_column(Text)
    lsl: Mapped[float | None] = mapped_column(Double)
    usl: Mapped[float | None] = mapped_column(Double)


class MaterialConsumption(Base):
    """Genealogy: which material lot went into which part."""

    __tablename__ = "material_consumption"
    __table_args__ = _fks("material_consumption")

    id: Mapped[int] = _id()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = _uuid()
    import_job_id: Mapped[uuid.UUID] = _uuid()
    source_row: Mapped[int] = mapped_column(Integer, nullable=False)
    line: Mapped[str] = mapped_column(Text, nullable=False)
    serial_no: Mapped[str] = mapped_column(Text, nullable=False)
    material_type: Mapped[str] = mapped_column(Text, nullable=False)
    lot_no: Mapped[str] = mapped_column(Text, nullable=False)
    supplier_code: Mapped[str | None] = mapped_column(Text)
    qty: Mapped[float | None] = mapped_column(Double)
    uom: Mapped[str | None] = mapped_column(Text)
    ts: Mapped[datetime] = _ts()


class QualityResult(Base):
    """An inspection result: pass, or fail with a defect code (raw_value keeps matched text)."""

    __tablename__ = "quality_results"
    __table_args__ = _fks("quality_results")

    id: Mapped[int] = _id()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = _uuid()
    import_job_id: Mapped[uuid.UUID] = _uuid()
    source_row: Mapped[int] = mapped_column(Integer, nullable=False)
    line: Mapped[str] = mapped_column(Text, nullable=False)
    station: Mapped[str] = mapped_column(Text, nullable=False)
    serial_no: Mapped[str] = mapped_column(Text, nullable=False)
    check_code: Mapped[str | None] = mapped_column(Text)
    result: Mapped[str] = mapped_column(Text, nullable=False)
    defect_code: Mapped[str | None] = mapped_column(Text)
    raw_value: Mapped[str | None] = mapped_column(Text)
    inspector_id: Mapped[str | None] = mapped_column(Text)
    ts: Mapped[datetime] = _ts()
    remarks: Mapped[str | None] = mapped_column(Text)


class EquipmentEvent(Base):
    """Tool changes, alarms, downtime and maintenance at a station (no serial)."""

    __tablename__ = "equipment_events"
    __table_args__ = (
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
        ForeignKeyConstraint(
            ["tenant_id", "import_job_id"], ["import_jobs.tenant_id", "import_jobs.id"]
        ),
        Index("ix_equipment_events_import_job_id", "import_job_id"),
        Index(
            "ix_equipment_events_plant_station_ts", "tenant_id", "plant_id", "station", "ts_start"
        ),
    )

    id: Mapped[int] = _id()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    plant_id: Mapped[uuid.UUID] = _uuid()
    import_job_id: Mapped[uuid.UUID] = _uuid()
    source_row: Mapped[int] = mapped_column(Integer, nullable=False)
    line: Mapped[str] = mapped_column(Text, nullable=False)
    station: Mapped[str] = mapped_column(Text, nullable=False)
    event_type: Mapped[str] = mapped_column(Text, nullable=False)
    ts_start: Mapped[datetime] = _ts()
    ts_end: Mapped[datetime | None] = _ts(nullable=True)
    equipment_id: Mapped[str | None] = mapped_column(Text)
    code: Mapped[str | None] = mapped_column(Text)
    text: Mapped[str | None] = mapped_column(Text)
    tool_out: Mapped[str | None] = mapped_column(Text)
    tool_in: Mapped[str | None] = mapped_column(Text)
    operator_id: Mapped[str | None] = mapped_column(Text)
    counter: Mapped[int | None] = mapped_column(BigInteger)
    ref: Mapped[str | None] = mapped_column(Text)
