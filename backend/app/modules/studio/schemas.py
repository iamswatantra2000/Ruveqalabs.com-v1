"""API shapes of the studio module."""

import uuid
from datetime import datetime

from pydantic import BaseModel


class WelcomeOut(BaseModel):
    seen: bool


class LoadedOut(BaseModel):
    process_id: uuid.UUID
    line: str
    code: str
    name: str
    version: int
    steps: int
    new: bool


class FileOut(BaseModel):
    stations: list[LoadedOut]


class StationRowOut(BaseModel):
    process_id: uuid.UUID
    code: str
    name: str
    version: int
    steps: int
    findings: int
    not_read: int
    versions: int


class LineOut(BaseModel):
    plant_id: uuid.UUID
    plant_code: str
    line: str
    stations: list[StationRowOut]


class LinesOut(BaseModel):
    lines: list[LineOut]


class StepOut(BaseModel):
    id: str
    kind: str
    title: str
    detail: str
    says: list[str]
    settings: dict[str, str]
    reads: list[str]
    writes: list[str]
    operator_sees: str | None


class LinkOut(BaseModel):
    source: str
    target: str
    when: str


class UseOut(BaseModel):
    step_id: str
    how: str


class ValueOut(BaseModel):
    name: str
    label: str
    unit: str
    type: str
    changed_by: list[UseOut]
    used_by: list[UseOut]


class FindingOut(BaseModel):
    kind: str
    step_id: str
    value: str | None
    title: str
    body: str
    steps: list[str]


class VersionOut(BaseModel):
    id: uuid.UUID
    number: int
    file_name: str
    created_at: datetime


class PastPartsOut(BaseModel):
    file_name: str
    parts: int
    first_at: datetime
    last_at: datetime
    values: list[str]


class StationOut(BaseModel):
    process_id: uuid.UUID
    plant_id: uuid.UUID
    plant_code: str
    line: str
    code: str
    name: str
    version: VersionOut
    versions: list[VersionOut]
    steps: list[StepOut]
    links: list[LinkOut]
    values: list[ValueOut]
    findings: list[FindingOut]
    not_read: list[str]
    past_parts: PastPartsOut | None
    time_zone: str


class MomentOut(BaseModel):
    serial: str
    at: datetime


class SideOut(BaseModel):
    version: VersionOut
    label: str
    made: int | None
    stopped: MomentOut | None
    holds: list[MomentOut]
    hold_count: int


class ChangedPartOut(BaseModel):
    serial: str
    at: datetime
    readings: dict[str, float | str | None]
    before: bool | None
    after: bool | None


class ChangeOut(BaseModel):
    kind: str
    title: str
    before: str | None
    after: str | None
    step_id: str | None
    side: str
    effect: str | None
    tone: str
    parts: list[ChangedPartOut]
    parts_total: int


class CompareOut(BaseModel):
    process_id: uuid.UUID
    plant_code: str
    line: str
    code: str
    name: str
    time_zone: str
    before: SideOut
    after: SideOut
    verdict: str
    title: str
    why: str | None
    fix: list[str]
    to_check: list[str]
    changes: list[ChangeOut]
    past_parts: PastPartsOut | None
