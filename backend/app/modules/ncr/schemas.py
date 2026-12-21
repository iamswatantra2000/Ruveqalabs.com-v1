"""Pydantic request/response models for the ncr module."""

import uuid
from datetime import date, datetime
from typing import Annotated, Any, Literal

from pydantic import AwareDatetime, BaseModel, Field, StringConstraints, model_validator

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=200)]
Short = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Long = Annotated[str, StringConstraints(strip_whitespace=True, max_length=4000)]
Serial = Annotated[str, StringConstraints(strip_whitespace=True, max_length=64)]


Number = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)]
Pieces = Annotated[int, Field(ge=1, le=100_000_000)]


Email = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        to_lower=True,
        max_length=254,
        pattern=r"^[^\s@,;<>\"]+@[^\s@,;<>\"]+\.[^\s@,;<>\"]+$",
    ),
]


class LotIn(BaseModel):
    number: Number
    pieces: Pieces | None = Field(None, description="Pieces that came back from this lot.")


class NcrUpdate(BaseModel):
    """The same form on an existing NCR (draft or investigating). The plant can't change: the
    number belongs to it."""

    title: Title
    customer: Short | None = None
    complaint_ref: Short | None = None
    part_no: Short | None = None
    defect_code: Short | None = None
    description: Long | None = None
    due_on: date | None = Field(None, description="When the customer wants the 8D.")
    serials: list[Serial] = Field(default_factory=list, max_length=500)
    investigate: bool = False
    by_hand: bool = Field(False, description="The numbers are typed: the plant has no data on them")
    unit_kind: Literal["serial", "lot"] = Field(
        "serial", description="Only for typed numbers; otherwise the plant data decides."
    )
    lots: list[LotIn] = Field(default_factory=list, max_length=500)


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
    unit_kind: str = "serial"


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
    time_zone: str = Field(description="The plant's IANA time zone; show every time in it.")
    customer: str | None
    complaint_ref: str | None
    part_no: str | None
    line: str | None
    defect_code: str | None
    defect_name: str | None
    returned: int
    created_by: uuid.UUID
    created_at: datetime
    contained_at: datetime | None
    submitted_by: uuid.UUID | None = None
    due_on: date | None = None
    late: bool = Field(False, description="The due date has passed and the 8D isn't approved.")
    supplier_code: str | None = Field(
        None, description="The supplier a person marked as the cause; never set by the app."
    )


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


class UnitOut(BaseModel):
    number: str
    pieces: int | None


class ChangeEntryOut(BaseModel):
    """A change a person typed on this NCR."""

    id: uuid.UUID
    kind: str
    started_at: datetime
    before: str | None
    after: str | None
    equipment_id: str | None
    reference: str | None


class NcrDetailOut(NcrOut):
    description: str | None
    serials: list[str]
    containment: dict[str, Any] | None = Field(
        description="The confirmed suspect range (a RangeOut), frozen at confirmation."
    )
    contained_by: str | None
    by_hand: bool = False
    unit_kind: str = "serial"
    units: list[UnitOut] = Field(default_factory=list)
    changes: list[ChangeEntryOut] = Field(default_factory=list)
    entered_by: dict[str, str] = Field(
        default_factory=dict,
        description="8D sections that rest on typed facts, and who typed them ('' if unknown).",
    )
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
    photos: list["PhotoOut"] = Field(default_factory=list)
    plant_name: str = ""


class PhotoOut(BaseModel):
    id: uuid.UUID
    section: str
    caption: str
    width: int
    height: int


class ActionOut(BaseModel):
    id: uuid.UUID
    ncr_id: uuid.UUID
    kind: str
    title: str
    owner: str
    owner_email: str | None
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
    why: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] = ""

    @model_validator(mode="after")
    def occurrence_says_why(self) -> "CauseIn":
        """Why it happened needs its proof; why it wasn't caught is often the whole answer."""
        if self.group == "occurrence" and len(self.why) < 10:
            raise ValueError("say how you know, in at least 10 characters")
        return self


class ChangeIn(BaseModel):
    kind: Literal["tool", "material", "person", "method", "setting", "measurement", "other"]
    started_at: AwareDatetime
    before: Short | None = None
    after: Short
    equipment_id: Short | None = None
    reference: Short | None = None


class ChangeDecisionIn(BaseModel):
    cause: bool
    why: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] = ""


class WhyIn(BaseModel):
    part: Literal["occurrence", "escape"]
    why: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=300)]
    because: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=600)]


class SectionIn(BaseModel):
    text: Annotated[str, StringConstraints(max_length=12000)] | None = None
    accept: bool = False
    whys: list[WhyIn] | None = Field(
        None, max_length=20, description="D4 only: the whole 5-Why. Leave out to keep it."
    )


class ReviewIn(BaseModel):
    approve: bool
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=2000)] | None = None


class ActionIn(BaseModel):
    kind: Literal["corrective", "preventive"]
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=300)]
    owner: Short
    owner_email: Email | None = None
    due_on: date
    check: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)] | None = None


class EmailIn(BaseModel):
    email: Email | None


class DueIn(BaseModel):
    due_on: date | None


class SupplierIn(BaseModel):
    supplier_code: str | None = Field(None, description="Empty or null clears it.")


class SupplierHintOut(BaseModel):
    supplier: str
    lots: list[str]
    parts: int = Field(description="How many of the NCR's serials or lots hold its material.")


class SupplierHintList(BaseModel):
    items: list[SupplierHintOut]


class LateOut(BaseModel):
    ncr_id: uuid.UUID
    number: str
    ncr_title: str
    title: str
    due_on: date
    days_late: int
    action_id: uuid.UUID | None = Field(description="None when the 8D itself is late.")
    owner: str | None
    has_email: bool
    reminded_at: datetime | None


class LateList(BaseModel):
    items: list[LateOut]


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
    equipment_id: str | None = None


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
    made_from: datetime | None = Field(None, description="Lots: when the first one began.")
    first_serial: str
    last_serial: str
    started_by: ChangeOut | None
    open_end: bool
    missing: list[str] = Field(
        default_factory=list,
        description="Affected parts this run doesn't hold; choosing it then needs a reason.",
    )


class LimitOut(BaseModel):
    station: str
    parameter: str
    unit: str | None
    side: str
    lim: float
    parts: int


class RangeUnitOut(BaseModel):
    number: str
    location: str
    pieces: int


class RangeOut(BaseModel):
    candidate: CandidateOut
    line: str
    returned: int
    parts: int
    out_of_limit: int
    caught_in_house: int
    limits: list[LimitOut]
    locations: dict[str, int]
    places: dict[str, str] = Field(description="Location name -> customer | scrapped; else stock.")
    limits_set: bool = Field(description="False: no limits cover these parts, so 0 says nothing.")
    unit_kind: str = "serial"
    units: list[RangeUnitOut] = Field(
        default_factory=list, description="The lots in the range and where their pieces are."
    )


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


class ListedIn(BaseModel):
    number: Number
    pieces: Pieces
    place: Literal["stock", "customer", "scrapped"]


class ByHandIn(BaseModel):
    units: list[ListedIn] = Field(min_length=1, max_length=1000)
    reason: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]


class ConfirmIn(BaseModel):
    pick: str | None = Field(None, description="Candidate id to block instead of the suggestion.")
    reason: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)] = Field(
        "", description="Needed when the picked run misses affected parts: why they differ."
    )
    manual: ManualRangeIn | None = Field(
        None, description="A range set by hand instead; `reason` is then required."
    )
    listed: ByHandIn | None = Field(None, description="The lots or serials, with no plant data.")


class TickIn(BaseModel):
    note: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)] | None = None


class FloorTaskOut(BaseModel):
    task: TaskOut
    time_zone: str
    ncr_number: str
    ncr_title: str
    part_no: str | None
    first_serial: str | None
    last_serial: str | None
    numbers: list[str] = Field(
        default_factory=list, description="The exact lots or serials to sort, when listed by hand."
    )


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
