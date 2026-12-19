"""Pydantic request/response models for the ingestion module."""

import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.ingestion.layouts import MAX_NAME, MAX_UNIT, FieldId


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


class ColumnOut(BaseModel):
    """A column of a file we had never seen; `field` is empty until it is clear or answered."""

    key: str  # send this back in ColumnIn
    header: str
    samples: list[str]  # its first different values
    distinct: int
    clock: bool  # every value is a time of day, with no date
    field: FieldId | None
    name: str | None  # what a measurement is called
    unit: str | None
    asked: bool


class MatchSheetOut(BaseModel):
    name: str
    rows: int
    skip: bool
    columns: list[ColumnOut]


class FactOut(BaseModel):
    label: str
    value: str | None = None
    at: datetime | None = None


class RowOut(BaseModel):
    kind: Literal["first", "failed"]
    row: int
    facts: list[FactOut]


class PreviewOut(BaseModel):
    sheet: str
    rows: list[RowOut]


class MatchOut(BaseModel):
    """What the file's columns hold. `confirmed`: a file of this layout was loaded before."""

    layout_id: uuid.UUID | None
    layout_name: str | None
    confirmed: bool
    answered: bool
    sheets: list[MatchSheetOut]
    preview: list[PreviewOut] = []
    parts: int = 0  # single parts; the pieces of lots are counted apart
    lots: int = 0
    pieces: int = 0
    changes: int = 0  # tool changes


class ColumnIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str
    field: FieldId
    name: str | None = Field(None, max_length=MAX_NAME)
    unit: str | None = Field(None, max_length=MAX_UNIT)


class SheetIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    skip: bool = False
    columns: list[ColumnIn] = []


class ColumnsIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sheets: list[SheetIn] = Field(min_length=1, max_length=200)


class LayoutIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=MAX_NAME)


ImportStatus = Literal[
    "needs_match", "needs_answer", "has_errors", "ready", "loaded", "rolled_back", "discarded"
]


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
    match: MatchOut | None


class ImportList(BaseModel):
    items: list[ImportOut]
    limit: int


class PlantHealthOut(BaseModel):
    plant_id: uuid.UUID
    plant_code: str
    plant_name: str
    parts: int
    lots: int = Field(description="Above 0: the plant tracks lots, and `parts` counts pieces.")
    first_at: datetime | None
    last_at: datetime | None
    stations: list[str]
    rows: dict[str, int]
    last_import: ImportOut | None
    time_zone: str


class DataHealth(BaseModel):
    plants: list[PlantHealthOut]
