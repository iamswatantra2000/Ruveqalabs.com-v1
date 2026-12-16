"""Pydantic request/response models for the ncr module."""

import uuid
from datetime import date, datetime
from typing import Annotated, Any, Literal

from pydantic import AwareDatetime, BaseModel, Field, StringConstraints

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=200)]
Short = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Long = Annotated[str, StringConstraints(strip_whitespace=True, max_length=4000)]
Serial = Annotated[str, StringConstraints(strip_whitespace=True, max_length=64)]


class NcrUpdate(BaseModel):
    """The same form on an existing NCR (draft or investigating). The plant can't change: the
    number belongs to it."""

    title: Title
    customer: Short | None = None
    complaint_ref: Short | None = None
    part_no: Short | None = None
    defect_code: Short | None = None
    description: Long | None = None
    serials: list[Serial] = Field(default_factory=list, max_length=500)
    investigate: bool = False


class NcrCreate(NcrUpdate):
    """The New NCR form (S09). With `investigate` the NCR starts investigating at once, which
    needs at least one serial, all known in the plant's data; otherwise it's saved as a draft."""

    plant_id: uuid.UUID


class HistoryItemOut(BaseModel):
    at: datetime
    who: str | None
    action: str = Field(description="e.g. ncr.status_changed; the UI phrases it.")
    data: dict[str, Any]


class HistoryOut(BaseModel):
    items: list[HistoryItemOut] = Field(description="Newest first.")


class SerialCheckIn(BaseModel):
    plant_id: uuid.UUID
    serials: list[Serial] = Field(max_length=500)


class SerialCheckOut(BaseModel):
    found: list[str]
    unknown: list[str]
    lines: list[str]
    part_nos: list[str]
    first_at: datetime | None
    last_at: datetime | None


class DefectRejectsIn(BaseModel):
    plant_id: uuid.UUID
    defect_code: Short
    import_id: uuid.UUID | None = None


class RejectOut(BaseModel):
    serial_no: str
    line: str
    station: str
    at: datetime
    raw_value: str | None


class DefectRejectsOut(BaseModel):
    """Parts the plant's own inspections rejected for the defect, from one import (the newest
    unless `import_id` was given); `rejects` holds the first 500, oldest first."""

    import_id: uuid.UUID | None
    defect_code: str
    total: int
    rejects: list[RejectOut]


class NcrOut(BaseModel):
    id: uuid.UUID
    number: str
    title: str
    status: str
    plant_id: uuid.UUID
    plant_code: str
    customer: str | None
    complaint_ref: str | None
    part_no: str | None
    line: str | None
    defect_code: str | None
    returned: int
    created_by: uuid.UUID
    created_at: datetime
    contained_at: datetime | None
    submitted_by: uuid.UUID | None = None


class PulseOut(BaseModel):
    """Plant numbers for the Quality Intelligence dashboard, across the caller's plants."""

    open: int
    raised_this_week: int
    raised_weekly: list[int] = Field(description="NCRs raised per week, 8 weeks, oldest first.")
    not_contained: int = Field(description="NCRs still in draft or investigating.")
    parts_to_sort: int = Field(description="Parts on open sort tasks of NCRs not closed.")
    parts_to_sort_ncr: str | None = Field(description="The NCR holding the most of them.")
    median_days_to_close: float | None = Field(description="NCRs closed in the last 90 days.")
    closed_90d: int
    complaints_30d: int = Field(description="NCRs with a customer, raised in the last 30 days.")
    escaped_items_30d: int


class NcrList(BaseModel):
    items: list[NcrOut]
    limit: int = Field(description="Newest first; at most this many.")


class TaskOut(BaseModel):
    id: uuid.UUID
    ncr_id: uuid.UUID
    kind: str
    location: str
    title: str
    parts: int
    status: str
    done_by: str | None
    done_at: datetime | None
    note: str | None


class NcrDetailOut(NcrOut):
    description: str | None
    serials: list[str]
    containment: dict[str, Any] | None = Field(
        description="The confirmed suspect range (a RangeOut), frozen at confirmation."
    )
    contained_by: str | None
    tasks: list[TaskOut]
    findings: dict[str, Any] | None = Field(
        None, description="Find cause: ranked factors, ruled-out factors, timeline (frozen)."
    )
    report: dict[str, Any] | None = Field(None, description="8D sections D1-D8.")
    actions: list["ActionOut"] = Field(default_factory=list)
    people: dict[str, str | None] = Field(default_factory=dict)
    review_note: str | None = None
    submitted_at: datetime | None = None
    approved_at: datetime | None = None
    closed_at: datetime | None = None
    ai_available: bool = False
    approvers: list[str] = Field(
        default_factory=list, description="Who can approve the 8D, never the sender."
    )


class ActionOut(BaseModel):
    id: uuid.UUID
    ncr_id: uuid.UUID
    kind: str
    title: str
    owner: str
    due_on: date
    check: str | None
    status: str
    evidence: str | None
    done_by: uuid.UUID | None
    done_at: datetime | None


class DecisionIn(BaseModel):
    decision: Literal["confirmed", "dismissed", ""]
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] | None = None


class CauseIn(BaseModel):
    """A cause the engineer found outside the plant data (a lab result, a Gemba walk)."""

    group: Literal["occurrence", "escape"]
    label: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=200)]
    why: Annotated[str, StringConstraints(strip_whitespace=True, min_length=10, max_length=1000)]


class SectionIn(BaseModel):
    text: Annotated[str, StringConstraints(max_length=12000)] | None = None
    accept: bool = False


class ReviewIn(BaseModel):
    approve: bool
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=2000)] | None = None


class ActionIn(BaseModel):
    kind: Literal["corrective", "preventive"]
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=300)]
    owner: Short
    due_on: date
    check: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)] | None = None


class ActionDoneIn(BaseModel):
    evidence: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=3, max_length=2000)
    ]


class ChangeOut(BaseModel):
    station: str
    at: datetime
    tool_out: str | None
    tool_in: str | None
    operator_id: str | None
    source_row: int


class CandidateOut(BaseModel):
    id: str
    kind: str
    key: str
    value: str
    label: str
    reason: str
    parts: int
    from_ts: datetime
    to_ts: datetime
    first_serial: str
    last_serial: str
    started_by: ChangeOut | None
    open_end: bool


class LimitOut(BaseModel):
    station: str
    parameter: str
    unit: str | None
    side: str
    lim: float
    parts: int


class RangeOut(BaseModel):
    candidate: CandidateOut
    line: str
    returned: int
    parts: int
    out_of_limit: int
    caught_in_house: int
    limits: list[LimitOut]
    locations: dict[str, int]


class TraceOut(BaseModel):
    check: SerialCheckOut
    line: str | None
    candidates: list[CandidateOut]
    suggested: RangeOut | None


class ManualRangeIn(BaseModel):
    """Two serials or two times; every part finished between them is suspect."""

    from_serial: Serial | None = None
    to_serial: Serial | None = None
    from_ts: AwareDatetime | None = None
    to_ts: AwareDatetime | None = None
    reason: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)] = ""


class ConfirmIn(BaseModel):
    pick: str | None = Field(None, description="Candidate id to block instead of the suggestion.")
    manual: ManualRangeIn | None = Field(
        None, description="A range set by hand instead; `reason` is then required."
    )


class TickIn(BaseModel):
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)] | None = None


class FloorTaskOut(BaseModel):
    task: TaskOut
    ncr_number: str
    ncr_title: str
    part_no: str | None
    first_serial: str | None
    last_serial: str | None


class FloorTaskList(BaseModel):
    items: list[FloorTaskOut]


NcrDetailOut.model_rebuild()


class ComplaintIn(BaseModel):
    plant_id: uuid.UUID
    text: Annotated[str, StringConstraints(max_length=20_000)]


class ComplaintOut(BaseModel):
    customer: str
    complaint_ref: str
    part_no: str
    defect_code: str
    description: str
    serials: list[str]
    model: str
