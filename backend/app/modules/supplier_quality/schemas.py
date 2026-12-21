"""API shapes of the supplier_quality module."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class SupplierRowOut(BaseModel):
    supplier: str
    lots: int
    parts_built: int = Field(description="Pieces built with its lots, each part once. 0: none.")
    ncrs_open: int
    ncrs_closed: int
    parts_reported: int = Field(description="Pieces reported on NCRs a person marked as theirs.")
    ppm: float | None = Field(
        description="parts_reported / parts_built x 1,000,000; null if 0 built."
    )
    median_days_to_close: float | None


class SupplierListOut(BaseModel):
    days: int | None
    since: datetime | None
    suppliers: list[SupplierRowOut]


class NcrLineOut(BaseModel):
    id: uuid.UUID
    number: str
    title: str
    status: str
    plant_code: str
    created_at: datetime
    closed_at: datetime | None
    parts_reported: int


class SupplierDetailOut(BaseModel):
    days: int | None
    row: SupplierRowOut
    ncrs: list[NcrLineOut]
