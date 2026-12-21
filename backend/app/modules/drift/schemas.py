"""Pydantic request/response models for the drift module."""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

Reason = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]


class ChangeOut(BaseModel):
    kind: str = Field(description='"tool" for a tool change, else the kind of plant change.')
    before: str | None
    after: str | None
    at: datetime


class WarningOut(BaseModel):
    id: uuid.UUID
    plant_id: uuid.UUID
    line: str | None
    station: str
    equipment_id: str | None
    parameter: str
    unit: str | None
    part_no: str | None
    kind: Literal["jump", "creep"]
    after_change: bool = Field(description="Found while learning the new normal after a change.")
    settled: bool = Field(description="Its level is the normal now; checking it changes nothing.")
    started_at: datetime
    found_at: datetime
    last_at: datetime = Field(description="The newest part looked at.")
    ended_at: datetime | None = Field(description="A later tool change started afresh.")
    normal: float
    now: float
    low: float | None
    high: float | None
    parts: int = Field(description="Parts measured since it started.")
    outside: int = Field(description="Of them, outside the limits.")
    status: Literal["open", "checked", "removed"]
    checked_at: datetime | None
    checked_by: str | None
    reason: str | None
    ncr_id: uuid.UUID | None
    chart: list[tuple[datetime, float]] = Field(
        description="Averages, oldest first; in the list only a few, for a small picture."
    )


class WarningDetail(WarningOut):
    time_zone: str
    changes: list[ChangeOut]


class PlantOut(BaseModel):
    plant_id: uuid.UUID
    name: str
    time_zone: str
    checking: bool
    failed: bool = Field(description="The last check broke; it is tried again by itself.")
    newest_at: datetime | None = Field(description="When the newest measurement was taken.")
    watched: int = Field(description="Measurements watched.")
    learning: int = Field(description="Of them, with too few parts to know what is normal.")


class DriftOut(BaseModel):
    plants: list[PlantOut]
    open: list[WarningOut]
    checked: list[WarningOut]
    emails_on: bool


class CountOut(BaseModel):
    open: int


class PartOut(BaseModel):
    serial_no: str
    ts: datetime
    value: float
    outside: bool


class PartsOut(BaseModel):
    parts: int
    outside: int
    rows: list[PartOut] = Field(description="Those outside the limits first.")


class CheckedIn(BaseModel):
    reason: Reason
    ncr_id: uuid.UUID | None = Field(None, description="The NCR that was raised for it.")


class EmailIn(BaseModel):
    on: bool
