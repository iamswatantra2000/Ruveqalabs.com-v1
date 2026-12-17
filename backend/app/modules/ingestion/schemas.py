"""Pydantic request/response models for the ingestion module."""

import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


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


class ReadingOut(BaseModel):
    value: str  # send this back in FormatIn
    reads_as: str  # what the example would become


class QuestionOut(BaseModel):
    """The file could mean two things; `value` is the first such cell, `count` how many."""

    key: Literal["date_order", "decimal"]
    count: int
    sheet: str
    row: int
    column: str
    value: str
    options: list[ReadingOut]


class FormatIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date_order: Literal["dmy", "mdy"] | None = None
    decimal: Literal[".", ","] | None = None


ImportStatus = Literal["needs_answer", "has_errors", "ready", "loaded", "rolled_back", "discarded"]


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
    questions: list[QuestionOut]
    read_as: dict[str, str]
    time_zone: str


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
    time_zone: str


class DataHealth(BaseModel):
    plants: list[PlantHealthOut]
