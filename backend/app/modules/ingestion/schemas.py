"""Pydantic request/response models for the ingestion module."""

import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel


class SheetOut(BaseModel):
    name: str
    label: str
    rows: int
    tables: list[str]
    header_row: int


class SheetCounts(BaseModel):
    rows: int
    errors: int
    warnings: int


class SummaryOut(BaseModel):
    rows_checked: int
    ready: int
    warnings: int
    errors: int
    by_sheet: dict[str, SheetCounts]


class IssueOut(BaseModel):
    level: Literal["error", "warning", "info"]
    code: str
    message: str
    sheet: str | None
    row: int | None
    column: str | None
    value: Any = None


ImportStatus = Literal["has_errors", "ready", "loaded", "rolled_back", "discarded"]


class ImportOut(BaseModel):
    id: uuid.UUID
    number: str
    status: ImportStatus
    plant_id: uuid.UUID
    plant_code: str
    file_name: str
    file_size: int
    template: str
    sheets: list[SheetOut]
    summary: SummaryOut
    loaded_counts: dict[str, int] | None
    created_by: uuid.UUID
    created_at: datetime
    loaded_at: datetime | None
    rolled_back_at: datetime | None


class ImportDetail(ImportOut):
    issues: list[IssueOut]
    issues_shown: int


class ImportList(BaseModel):
    items: list[ImportOut]
    limit: int


class PlantHealthOut(BaseModel):
    plant_id: uuid.UUID
    plant_code: str
    plant_name: str
    parts: int
    first_at: datetime | None
    last_at: datetime | None
    stations: list[str]
    rows: dict[str, int]
    last_import: ImportOut | None


class DataHealth(BaseModel):
    plants: list[PlantHealthOut]
