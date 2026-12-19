"""Pydantic request/response models for the ask module."""

import uuid
from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Question = Literal["lot_used", "history", "tool_parts", "tool_changes", "failures", "dispatch"]
Value = Annotated[str, StringConstraints(strip_whitespace=True, max_length=80)]
# Far enough from the ends of the calendar that adding a day or a time zone can't overflow.
Day = Annotated[date, Field(ge=date(1970, 1, 1), le=date(2999, 12, 31))]


class AskedIn(BaseModel):
    """The question before this one in the chat, so "and on 17 november?" can follow it."""

    model_config = ConfigDict(extra="forbid")

    question: Question
    value: Value = ""
    first: Day | None = Field(default=None, alias="from")
    last: Day | None = Field(default=None, alias="to")


class ReadIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    plant_id: uuid.UUID
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]
    last: AskedIn | None = None


class ReadOut(BaseModel):
    """How a typed question was read. `question` null: the app can't answer it. `need`: ask the
    person for the number or the days first. The answer comes from /ask/answer."""

    question: Question | None
    value: str
    first: date | None = Field(serialization_alias="from")
    last: date | None = Field(serialization_alias="to")
    need: Literal["value", "days"] | None


class ExampleOut(BaseModel):
    """A question this plant can ask now, with a value from its own data: "Tool", "T-42"."""

    question: Question
    label: str
    value: str


class DefectOut(BaseModel):
    code: str
    name: str | None


class StartOut(BaseModel):
    """What the plant can be asked about now. A question with no records is left out."""

    plant_name: str
    time_zone: str
    data_from: datetime | None
    data_to: datetime | None
    examples: list[ExampleOut]
    defects: list[DefectOut]
    typing: bool  # false: AI is off, so only the six questions can be picked


class PlaceOut(BaseModel):
    label: str
    pieces: int
    detail: str
    meaning: Literal["customer", "scrapped", "stock"] | None


class GroupOut(BaseModel):
    """The answer's parts split up: where they are now, or by defect."""

    title: str
    rows: list[PlaceOut]


class ColumnOut(BaseModel):
    """`kind`: how to show it. Times come as ISO times, or as a date when only the day is known."""

    key: str
    label: str
    kind: Literal["text", "code", "time"]


class RowOut(BaseModel):
    cells: dict[str, str | None]
    alert: str | None  # the cell that is outside the plant's limits


class TableOut(BaseModel):
    """Records, each with the row of the plant's file. `total` counts all of them; `rows` holds
    the first ones, and the rest come from /ask/answer/records."""

    title: str
    columns: list[ColumnOut]
    rows: list[RowOut]
    total: int


class AnswerOut(BaseModel):
    """`status` says which screen to show. `lead` and `rest` are the answer in words, written by
    our code and never by an AI. `value` is the number as the plant writes it."""

    status: Literal["answered", "not_found", "no_records"]
    question: Question
    plant_name: str
    time_zone: str
    data_from: datetime | None
    data_to: datetime | None
    value: str
    lead: str
    rest: str | None
    pieces: int
    note: str | None
    group: GroupOut | None
    tables: list[TableOut]


class RecordsOut(BaseModel):
    rows: list[RowOut]
