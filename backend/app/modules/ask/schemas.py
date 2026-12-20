"""Pydantic request/response models for the ask module."""

import uuid
from datetime import date, datetime
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Question = Literal["lot_used", "history", "tool_parts", "tool_changes", "failures", "dispatch"]
Value = Annotated[str, StringConstraints(strip_whitespace=True, max_length=80)]
# Far enough from the ends of the calendar that adding a day or a time zone can't overflow.
Day = Annotated[date, Field(ge=date(1970, 1, 1), le=date(2999, 12, 31))]


AnyQuestion = Question | Literal["quality"]
About = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=400)]


class AskedIn(BaseModel):
    """One of the six questions, with its values."""

    model_config = ConfigDict(extra="forbid")

    question: Question
    value: Value = ""
    first: Day | None = Field(default=None, alias="from")
    last: Day | None = Field(default=None, alias="to")


class LastIn(AskedIn):
    """The question before this one in the chat, so "and on 17 november?" or "who owns it?" can
    follow it. `said`: what it was answered, for a question about quality."""

    question: AnyQuestion  # type: ignore[assignment]
    value: Annotated[str, StringConstraints(strip_whitespace=True, max_length=400)] = ""
    said: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1500)] = ""


Typed = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]


class ChatIn(BaseModel):
    """Which chat to keep the question in, and its place there. The app picks a new id for a new
    chat, so nothing is stored before something is asked."""

    model_config = ConfigDict(extra="forbid")

    id: uuid.UUID
    n: Annotated[int, Field(ge=1, le=1000)]


class ReadIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    plant_id: uuid.UUID
    text: Typed
    last: LastIn | None = None
    chat: ChatIn | None = None


class AnswerIn(AskedIn):
    """A question asked in a chat. `text`: what the person typed or clicked. `latest`: the days
    are ours, not theirs, as /ask/read said; the answer then says so."""

    plant_id: uuid.UUID
    latest: bool = False
    text: Typed
    chat: ChatIn


class TellIn(BaseModel):
    """A question about quality. `about`: it complete on its own, as /ask/read gave it."""

    model_config = ConfigDict(extra="forbid")

    plant_id: uuid.UUID
    text: Typed
    about: About
    chat: ChatIn


class NextOut(BaseModel):
    """A question to ask next, ready for /ask/answer, or for /ask/tell when it is "quality"."""

    text: str
    question: AnyQuestion
    value: str
    first: date | None = Field(serialization_alias="from")
    last: date | None = Field(serialization_alias="to")


class ReadOut(BaseModel):
    """How a typed question was read. `question` null: the app can't answer it. `need`: ask the
    person for the number or the days first. The answer comes from /ask/answer."""

    question: AnyQuestion | None
    value: str  # for "quality": the question complete on its own
    first: date | None = Field(serialization_alias="from")
    last: date | None = Field(serialization_alias="to")
    need: Literal["value", "days"] | None
    latest: bool = False  # no days were typed, so these are the latest with data
    talk: str | None = None  # small talk, which kind; `say` is the reply
    say: list[str] = []
    next: list[NextOut] = []  # only when it can't be answered: questions that can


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
    value: str | None  # a place or a defect: what to ask to see only its records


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
    the first ones, and the rest come from /ask/answer/records. `file`: the whole list can be
    downloaded from /ask/answer/file."""

    title: str
    columns: list[ColumnOut]
    rows: list[RowOut]
    total: int
    file: bool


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
    next: list[NextOut]


class LineOut(BaseModel):
    text: str
    cites: list[str]  # ids in `sources`


class SourceOut(BaseModel):
    """What a sentence rests on. `ref`: the NCR's id, the guide's address, or for "trace" which
    of the six questions shows the records."""

    id: str
    kind: Literal["ncr", "list", "late", "guide", "trace", "general"]
    label: str
    ref: str


class ToldOut(BaseModel):
    """An answer written by AI from the sources it names; our code dropped what they don't hold
    up (`left_out`). "nothing": the plant's records don't say."""

    status: Literal["answered", "nothing"]
    about: str
    lines: list[LineOut]
    sources: list[SourceOut]
    left_out: int
    next: list[NextOut]


class SuggestionOut(BaseModel):
    label: str  # what it is: "Material lot"
    value: str


class ChatOut(BaseModel):
    id: uuid.UUID
    title: str
    updated_at: datetime


class TurnOut(BaseModel):
    """A saved question. `read` and `answer` are what /ask/read and /ask/answer sent then."""

    n: int
    text: str
    outcome: Literal["done", "need", "cant"]
    read: dict[str, Any] | None
    answer: dict[str, Any] | None
    asked_at: datetime


class RecordsOut(BaseModel):
    rows: list[RowOut]
