"""API shapes of the pareto module."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class BarOut(BaseModel):
    code: str | None = Field(description="Null: rejected with no defect code.")
    name: str | None
    parts: int = Field(description="Rejected parts, each once per defect.")
    share: float = Field(description="Percent of all rejected parts.")
    running: float = Field(description="Running share, worst first.")
    rate: float | None = Field(description="Per 1,000 parts checked.")
    rising: bool


class ChoicesOut(BaseModel):
    lines: list[str]
    stations: list[str]
    part_nos: list[str]


class OverviewOut(BaseModel):
    weeks: int | None
    where: tuple[str, str] | None
    says: str
    judged: bool = Field(description="False: too few weeks to say what is rising.")
    latest_week: str | None
    bars: list[BarOut]
    choices: ChoicesOut
    first_week: str | None
    last_week: str | None
    time_zone: str


class WeekOut(BaseModel):
    week: str
    parts: int
    checked: int
    rate: float | None


class CountOut(BaseModel):
    name: str
    parts: int


class PartOut(BaseModel):
    serial_no: str
    plant_id: uuid.UUID
    plant_code: str
    at: datetime
    line: str | None
    station: str | None
    part_no: str | None
    remarks: str | None


class DetailOut(BaseModel):
    weeks: int | None
    where: tuple[str, str] | None
    judged: bool
    latest_week: str | None
    bar: BarOut
    before_rate: float | None = Field(description="The earlier weeks' rate, when judged.")
    trend: list[WeekOut]
    stations: list[CountOut]
    part_nos: list[CountOut]
    total: int = Field(description="All parts first rejected for this defect.")
    parts: list[PartOut] = Field(description="The first 10 (1,000 with all), oldest first.")
    time_zone: str
