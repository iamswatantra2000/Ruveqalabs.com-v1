"""Pydantic request/response models for the masterdata module."""

import uuid
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

Short = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Example = Annotated[str, StringConstraints(strip_whitespace=True, max_length=60)]
Meaning = Literal["stock", "customer", "scrapped"]


class LocationOut(BaseModel):
    name: str
    meaning: Meaning | None = Field(description="Null until someone says what it is.")
    parts: int


class DefectOut(BaseModel):
    code: str
    name: str | None = Field(description="Null until someone names it.")
    parts: int


class LimitRow(BaseModel):
    id: uuid.UUID
    part_no: str
    station: str
    parameter: str
    unit: str | None
    low: float | None
    high: float | None


class MeasuredOut(BaseModel):
    station: str
    parameter: str
    unit: str | None


class SettingsOut(BaseModel):
    plant_id: uuid.UUID
    plant_name: str
    time_zone: str
    time_zone_locked: bool
    locations: list[LocationOut]
    defects: list[DefectOut]
    limits: list[LimitRow]
    serial_example: str | None
    staff_id_example: str | None
    parts: list[str] = Field(description="Part numbers in the plant's data.")
    measured: list[MeasuredOut] = Field(description="What the plant's data measures, and where.")


class NewNamesOut(BaseModel):
    locations: int
    defects: int


class SerialFitOut(BaseModel):
    fits: int
    total: int


class DefectChoice(BaseModel):
    code: str
    name: str | None


class DefectChoices(BaseModel):
    items: list[DefectChoice]


class TimeZoneIn(BaseModel):
    time_zone: Short


class LocationIn(BaseModel):
    name: Short
    meaning: Meaning


class LocationsIn(BaseModel):
    items: list[LocationIn] = Field(min_length=1, max_length=1000)


class DefectIn(BaseModel):
    code: Short
    name: Short


class DefectsIn(BaseModel):
    items: list[DefectIn] = Field(min_length=1, max_length=1000)


class LimitIn(BaseModel):
    id: uuid.UUID | None = None
    part_no: Short
    station: Short
    parameter: Short
    unit: Annotated[str, StringConstraints(strip_whitespace=True, max_length=20)] | None = None
    low: float | None = Field(None, allow_inf_nan=False)
    high: float | None = Field(None, allow_inf_nan=False)


class LimitsIn(BaseModel):
    """Only what changed, so two people editing different limits don't undo each other."""

    items: list[LimitIn] = Field(default_factory=list, max_length=5000)
    removed: list[uuid.UUID] = Field(default_factory=list, max_length=5000)


class IdsIn(BaseModel):
    serial_example: Example | None = None
    staff_id_example: Example | None = None
