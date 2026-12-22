"""API shapes of the capability module."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class RowOut(BaseModel):
    id: str = Field(description="Opaque; names the plant, measurement and tool.")
    plant_id: uuid.UUID
    plant_code: str
    line: str
    station: str
    equipment_id: str | None
    parameter: str
    unit: str | None
    part_no: str | None
    tool: str | None = Field(description="Null when the station has no recorded tool changes.")
    low: float | None
    high: float | None
    parts: int
    mean: float | None
    cp: float | None = Field(description="Needs both limits.")
    cpk: float | None = Field(description="Null with too few parts or no limits.")
    pp: float | None
    ppk: float | None
    level: str = Field(description="good (>= 1.67), fair (>= 1.33), poor, or unknown.")
    why: str = Field(description="capable, spread, off_centre, too_few or no_limits.")
    near: str | None = Field(description="The limit the process runs closer to.")
    says: str = Field(description="The one plain sentence for the screen.")
    first_at: datetime
    last_at: datetime


class OverviewOut(BaseModel):
    weeks: int | None
    rows: list[RowOut]


class BinOut(BaseModel):
    start: float
    end: float
    parts: int


class WeekOut(BaseModel):
    week: str
    parts: int
    cpk: float | None
    ppk: float | None


class ChangeOut(BaseModel):
    at: datetime
    before: str | None
    after: str | None
    before_cpk: float | None


class DetailOut(BaseModel):
    weeks: int | None
    time_zone: str
    row: RowOut
    sd_within: float | None
    sd_overall: float | None
    care: bool = Field(description="Values don't follow a bell curve: read with care.")
    outside: int = Field(description="Parts measured outside the limits in the period.")
    bins: list[BinOut]
    trend: list[WeekOut]
    change: ChangeOut | None
