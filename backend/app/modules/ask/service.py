"""Public interface of the ask module; the only thing other modules may import.

Traceability Q&A (ADR-016): six fixed questions, each a tested search in mesdata. This module
checks the plant and the value, says what the plant's own names mean, and writes the sentence.
"""

import uuid
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime, time, timedelta
from itertools import groupby
from zoneinfo import ZoneInfo

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.modules.ai_gateway import service as ai
from app.modules.ask import reader, words
from app.modules.ask.words import count, names
from app.modules.eightd import service as eightd
from app.modules.identity.service import Actor, context_of
from app.modules.ingestion import service as ingestion
from app.modules.masterdata import service as masterdata
from app.modules.mesdata import service as mesdata
from app.modules.tenancy import service as tenancy

FIRST = 5  # records shown with the answer; the rest come on "Show more"

Meaning = dict[str, str | None]


@dataclass(frozen=True, slots=True)
class Ask:
    """One question with its values. `value`: the lot, part, tool, station, defect or note."""

    question: str
    value: str
    first: date | None = None  # plant days, both included
    last: date | None = None

    @classmethod
    def of(cls, question: str, value: str, first: date | None, last: date | None) -> "Ask":
        if question not in ("tool_parts", "failures"):
            first = last = None
        if not value and question != "failures":
            raise AppError(422, "no_value", "Type a number to look up.")
        if first and last and first > last:  # typed the wrong way round: the same days
            first, last = last, first
        return cls(question, value, first, last)

    def between(self, time_zone: str) -> tuple[datetime | None, datetime | None]:
        """The days as times on the plant's clock: [start of the first, end of the last)."""
        zone = ZoneInfo(time_zone)
        start = datetime.combine(self.first, time(), zone) if self.first else None
        end = datetime.combine(self.last + timedelta(days=1), time(), zone) if self.last else None
        return start, end


@dataclass(frozen=True, slots=True)
class Example:
    question: str
    label: str
    value: str


@dataclass(frozen=True, slots=True)
class Defect:
    code: str
    name: str | None


@dataclass(frozen=True, slots=True)
class Start:
    plant_name: str
    time_zone: str
    data_from: datetime | None
    data_to: datetime | None
    examples: list[Example]
    defects: list[Defect]
    typing: bool  # whether a typed question can be read now


@dataclass(frozen=True, slots=True)
class Place:
    label: str
    pieces: int
    detail: str
    meaning: str | None = None  # customer, scrapped or stock, when the plant has said so


@dataclass(frozen=True, slots=True)
class Group:
    title: str
    rows: list[Place]


@dataclass(frozen=True, slots=True)
class Column:
    key: str
    label: str
    kind: str = "text"


@dataclass(frozen=True, slots=True)
class Row:
    cells: dict[str, str | None]
    alert: str | None = None


@dataclass(frozen=True, slots=True)
class Table:
    title: str
    columns: list[Column]
    rows: list[Row]
    total: int


@dataclass(frozen=True, slots=True)
class Said:
    """What one question found, before the plant's name and dates are put on it."""

    value: str
    lead: str
    rest: str | None = None
    status: str = "answered"
    pieces: int = 0
    note: str | None = None
    group: Group | None = None
    tables: list[Table] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class Answer:
    status: str
    question: str
    plant_name: str
    time_zone: str
    data_from: datetime | None
    data_to: datetime | None
    value: str
    lead: str
    rest: str | None
    pieces: int
    note: str | None
    group: Group | None
    tables: list[Table]


@dataclass(frozen=True, slots=True)
class Plant:
    """What every question needs of the plant it is asked about."""

    s: AsyncSession
    id: uuid.UUID
    time_zone: str
    year: int | None  # of its newest data; days in another year are written with theirs


NONE_YET = {
    "lot_used": "material lots",
    "history": "finished parts or lots",
    "tool_parts": "records of which tool made a part",
    "tool_changes": "tool changes",
    "failures": "inspection results",
    "dispatch": "dispatch notes",
}


async def start(sessions: Sessions, actor: Actor, plant_id: uuid.UUID) -> Start:
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        (plant,) = await tenancy.plants(s, [plant_id])
        (cov,) = await mesdata.coverage(s, [plant_id])
        x = await mesdata.examples(s, plant_id)
        book = await masterdata.defects(s, plant_id)
        codes = await _codes(s, plant_id, book)
    failed_on = x.failed_at and x.failed_at.astimezone(ZoneInfo(plant.time_zone)).date()
    found = (
        ("lot_used", "Lot", x.lot),
        ("history", "Lot" if x.unit_is_lot else "Part", x.unit),
        ("tool_parts", "Tool", x.tool),
        ("tool_changes", "Machine" if x.station_is_machine else "Station", x.station),
        ("failures", "", failed_on.isoformat() if failed_on else "" if x.checked else None),
        ("dispatch", "Note", x.note),
    )
    return Start(
        plant.name,
        plant.time_zone,
        cov.first_at,
        cov.last_at,
        [Example(q, label, value) for q, label, value in found if value is not None],
        [Defect(c, book.name(c)) for c in sorted(set(codes.values()))],
        ai.available(),
    )


READ_SECONDS = 20  # a person is waiting; after this the chat offers "Try again"
KINDS = {
    "lot_used": "lot",
    "history": "unit",
    "tool_parts": "tool",
    "tool_changes": "station",
    "dispatch": "note",
}


async def read(
    sessions: Sessions, actor: Actor, plant_id: uuid.UUID, text: str, last: reader.Last | None
) -> reader.Read:
    """A typed question as one of the six, with its values. The search itself is `answer`."""
    actor.check_plant(plant_id)
    ctx = context_of(actor.session)
    async with tenant_transaction(sessions, ctx) as s:
        (plant,) = await tenancy.plants(s, [plant_id])
        (cov,) = await mesdata.coverage(s, [plant_id])
        book = await masterdata.defects(s, plant_id)
        mask = eightd.Mask(None, await masterdata.staff_ids(s, plant_id))
    zone = ZoneInfo(plant.time_zone)
    first, end = (t.astimezone(zone).date() if t else None for t in (cov.first_at, cov.last_at))
    masked = mask(reader.prompt(text, last))
    said = await ai.structured(
        sessions,
        ctx,
        plant_id=plant_id,
        user_id=actor.user_id,
        entity_id=None,
        purpose="ask.read_question",
        system=reader.system(book, first, end, datetime.now(UTC).astimezone(zone).date()),
        prompt=masked,
        schema=reader.schema(book),
        fast=True,
        fake=lambda: reader.fake(text, last),
        max_tokens=2000,
        within=READ_SECONDS,
    )
    found = reader.checked(mask.undo_all(said.data), text, last, book)
    if found.question in KINDS and found.value:
        async with tenant_transaction(sessions, ctx) as s:
            return await _by_number(s, plant_id, found)
    return found


async def _by_number(s: AsyncSession, plant_id: uuid.UUID, found: reader.Read) -> reader.Read:
    """The plant's records know what a number is, the reader can only guess: "where did PP-5524
    go" is about a lot, not a part. A number that is nothing here keeps the question as read."""
    assert found.question
    if known := await mesdata.as_typed(s, plant_id, KINDS[found.question], found.value):
        return replace(found, value=known)
    others = [
        (question, known)
        for question, kind in KINDS.items()
        if question != found.question
        and (known := await mesdata.as_typed(s, plant_id, kind, found.value))
    ]
    if len(others) != 1:
        return found
    ((question, value),) = others
    if question == "tool_parts":
        return replace(found, question=question, value=value)
    return replace(found, question=question, value=value, first=None, last=None)


async def answer(sessions: Sessions, actor: Actor, plant_id: uuid.UUID, ask: Ask) -> Answer:
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        (plant,) = await tenancy.plants(s, [plant_id])
        (cov,) = await mesdata.coverage(s, [plant_id])
        zone = ZoneInfo(plant.time_zone)
        year = cov.last_at.astimezone(zone).year if cov.last_at else None
        p = Plant(s, plant_id, plant.time_zone, year)
        if not await _has_records(p, ask.question):
            lead = f"This plant has no {NONE_YET[ask.question]} yet."
            said = Said(ask.value, lead, status="no_records")
        else:
            said = await ANSWERS[ask.question](p, ask)
    return Answer(
        said.status,
        ask.question,
        plant.name,
        plant.time_zone,
        cov.first_at,
        cov.last_at,
        said.value,
        said.lead,
        said.rest,
        said.pieces,
        said.note,
        said.group,
        said.tables,
    )


async def records(
    sessions: Sessions, actor: Actor, plant_id: uuid.UUID, ask: Ask, *, limit: int, offset: int
) -> list[Row]:
    """More records of an answer. The history of one part is always sent whole."""
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        (plant,) = await tenancy.plants(s, [plant_id])
        p = Plant(s, plant_id, plant.time_zone, None)
        if ask.question in UNITS:
            return await _unit_rows(p, _units_asked(p, ask), None, limit, offset)
        if ask.question == "failures":
            book = await masterdata.defects(s, plant_id)
            return await _failed_rows(p, await _failed_in(p, ask, book), book, limit, offset)
        if ask.question == "tool_changes":
            changes = await mesdata.changes_at(s, plant_id, ask.value)
            return await _change_rows(p, changes[offset : offset + limit])
    return []


async def _has_records(p: Plant, question: str) -> bool:
    x = await mesdata.examples(p.s, p.id)
    return {
        "lot_used": x.lot,
        "history": x.unit,
        "tool_parts": x.tool,
        "tool_changes": x.station,
        "failures": x.checked or None,
        "dispatch": x.note,
    }[question] is not None


def _missing(what: str, value: str) -> Said:
    return Said(value, f"No {what} {value} in this plant.", "Check the number.", "not_found")


# ---- Questions 1, 3 and 6: which parts, and where they are now -------------------------------

UNITS = {"lot_used": "lot", "tool_parts": "tool", "dispatch": "note"}


def _units_asked(p: Plant, ask: Ask) -> mesdata.Asked:
    return mesdata.Asked(UNITS[ask.question], ask.value, *ask.between(p.time_zone))


async def _units(p: Plant, ask: Ask) -> Said:
    asked = _units_asked(p, ask)
    name = await mesdata.as_written(p.s, p.id, asked.kind, ask.value)
    if name is None:
        what = {"lot": "material lot", "tool": "tool", "note": "dispatch note"}[asked.kind]
        return _missing(what, ask.value)
    when = words.period(ask.first, ask.last, p.year)
    found = await mesdata.units_found(p.s, p.id, asked)
    if found is None:
        if asked.kind == "note":  # a newer export moved every part to another note
            return Said(name, f"{name} has no parts on it now.")
        return Said(name, f"Nothing ran on {name}{when}.")
    meaning = await _meanings(p, [x.location for x in found.places])
    parts = count(found.pieces, "piece" if found.has_lots else "part")
    lead = {
        "lot": f"{name} is in {parts}.",
        "tool": f"{parts} ran on {name}{when}.",
        "note": f"{name} lists {parts}.",
    }[asked.kind]
    note = None
    if found.shared:
        one = len(found.shared) == 1
        which = names(found.shared, "lots")
        note = (
            f"{which} {'was' if one else 'were'} running when the tool was changed, "
            f"so {'all of it is' if one else 'they are'} counted{'' if one else ' whole'}."
        )
    elif asked.kind == "note":
        zone = ZoneInfo(p.time_zone)
        on = sorted({t.astimezone(zone).date() for t in found.note_at or []})
        note = f"Dated {' and '.join(words.day(d, p.year) for d in on)}."
    return Said(
        name,
        lead,
        words.with_customer(found, meaning),
        pieces=found.pieces,
        note=note,
        group=Group("Where they are now", _places(found, meaning)),
        tables=[
            Table(
                "Lots" if found.has_lots else "Parts",
                _unit_columns(asked.kind, found),
                await _unit_rows(p, asked, meaning, FIRST, 0),
                found.units,
            )
        ],
    )


def _unit_columns(kind: str, found: mesdata.UnitsFound) -> list[Column]:
    lots = found.has_lots
    at = "Finished" if lots or kind == "note" else "Used" if kind == "lot" else "Ran"
    columns = [Column("number", "Lot" if lots else "Part", "code")]
    if kind == "note":
        columns.append(Column("part_no", "Part number"))
    if kind == "tool":
        columns.append(Column("station", "Station"))
    columns.append(Column("at", at, "time"))
    if lots:
        columns.append(Column("pieces", "Pieces"))
    columns.append(Column("where", "Where now"))
    if kind == "lot" and any(x.notes for x in found.places):
        columns.append(Column("note", "Dispatch note", "code"))
    return [*columns, Column("source", "Source")]


async def _unit_rows(
    p: Plant, asked: mesdata.Asked, meaning: Meaning | None, limit: int, offset: int
) -> list[Row]:
    found = await mesdata.unit_records(p.s, p.id, asked, limit=limit, offset=offset)
    if meaning is None:
        meaning = await _meanings(p, [r.location for r in found])
    passes = await _sources(p, "pass", [r.proof_job for r in found])
    made = await _sources(p, "made", [r.import_job_id for r in found])
    out = []
    for number, group in groupby(found, key=lambda r: r.serial_no):
        rows = list(group)
        first = rows[0]
        source: str | None = "Not finished in any file"
        if first.proof_job and first.proof_rows:
            source = f"{passes[first.proof_job]}, {words.rows(first.proof_rows)}"
        elif first.import_job_id:
            # A lot's rows all come from its newest export, so they share one file.
            seen = [r.source_row for r in rows if r.source_row is not None]
            source = f"{made[first.import_job_id]}, {words.rows(seen)}"
        finished = first.unit_kind == "lot" or asked.kind == "note"
        cells = {
            "number": number,
            "part_no": first.part_no,
            "station": first.stations,
            "at": _iso(first.ts if finished else first.used_at),
            "pieces": f"{sum(r.pieces for r in rows):,}",
            "where": _where(rows, meaning),
            "note": ", ".join(sorted({r.note for r in rows if r.note})) or None,
            "source": source,
        }
        out.append(Row(cells))
    return out


def _places(found: mesdata.UnitsFound, meaning: Meaning) -> list[Place]:
    said = [meaning.get(x.location or "") for x in found.places]
    out = []
    for x, m in zip(found.places, said, strict=True):
        # Parts in stock can already have a note: they are packed for it, but haven't left.
        detail = count(x.notes, "dispatch note") if x.notes and m == "customer" else ""
        if x.location is None:
            label = "Place not recorded"
        elif m == "stock":
            label = f"In stock, {x.location}"
        elif m is None:
            label, detail = x.location, "New name, not explained yet"
        else:
            label = "With the customer" if m == "customer" else "Scrapped"
            if said.count(m) > 1:  # two customers: name each
                label += f", {x.location}"
        if found.has_lots and not detail:
            detail = f"In {count(x.units, 'lot')}"
        out.append(Place(label, x.pieces, detail, m))
    return out


# ---- Question 2: the history of one part or lot ----------------------------------------------


async def _history(p: Plant, ask: Ask) -> Said:
    number = await mesdata.as_written(p.s, p.id, "unit", ask.value)
    if number is None:
        return _missing("part or lot", ask.value)
    limits = await masterdata.limits(p.s, p.id)
    h = await mesdata.history(p.s, p.id, number, limits)
    meaning = await _meanings(p, [r.location for r in h.made])
    on = h.made_from.astimezone(ZoneInfo(p.time_zone)).date() if h.made_from else None
    made_on = f"Made on {words.day(on, p.year)}." if on else None
    rest: str | None
    if not h.made:
        lead = f"{number} isn’t finished in any file."
        rest = f"First seen on {words.day(on, p.year)}." if on else None
    elif h.made[0].unit_kind == "lot":
        lead = f"{number} has {count(sum(r.pieces for r in h.made), 'piece')}."
        rest = made_on
    else:
        place = h.made[0].location
        rest = made_on
        lead = {
            "customer": f"{number} is with the customer.",
            "scrapped": f"{number} was scrapped.",
        }.get(meaning.get(place or "") or "", f"{number} is in {place}.")
        if place is None:
            lead, rest = f"{number} has no place in any file.", made_on
    steps = await _step_table(p, h.steps)
    rest_of_it = await _facts_table(p, h, meaning)
    return Said(
        number,
        lead,
        rest,
        pieces=sum(r.pieces for r in h.made) or 1,
        tables=[t for t in (steps, rest_of_it) if t.rows],
    )


async def _step_table(p: Plant, steps: list[mesdata.Step]) -> Table:
    parameters = {v["parameter"] for x in steps for v in x.values}
    last_words = {x.replace("_", " ").split()[-1].lower() for x in parameters if x.strip("_ ")}
    # "press_force" and "marking_force" are both a force; otherwise each value says what it is.
    alone = len(last_words) == 1
    title = words.label(parameters.pop()) if len(parameters) == 1 else "Measured"
    if alone and title == "Measured":
        title = words.label(last_words.pop())
    machines = any(x.equipment_id and x.equipment_id != x.station for x in steps)
    files = {
        False: await _sources(p, "pass", [x.import_job_id for x in steps if not x.measured_only]),
        True: await _sources(p, "value", [x.import_job_id for x in steps if x.measured_only]),
    }
    rows = []
    for x in steps:
        said = [words.measured(v, named=not alone) for v in x.values]
        cells = {
            "station": x.station,
            "machine": x.equipment_id,
            "tool": ", ".join(x.tools) or None,
            "value": ", ".join(t for t, _ in said) or None,
            "at": _iso(x.at),
            "source": f"{files[x.measured_only][x.import_job_id]}, {words.rows(x.rows)}",
        }
        rows.append(Row(cells, "value" if any(out for _, out in said) else None))
    columns = [
        Column("station", "Station"),
        *([Column("machine", "Machine", "code")] if machines else []),
        *([Column("tool", "Tool", "code")] if any(x.tools for x in steps) else []),
        *([Column("value", title)] if any(x.values for x in steps) else []),
        Column("at", "Time", "time"),
        Column("source", "Source"),
    ]
    return Table("How it was made", columns, rows, len(rows))


async def _facts_table(p: Plant, h: mesdata.History, meaning: Meaning) -> Table:
    book = await masterdata.defects(p.s, p.id)
    materials = await _sources(p, "material", [x.import_job_id for x in h.materials])
    checks = await _sources(p, "check", [x.import_job_id for x in h.checks])
    made = await _sources(p, "made", [x.import_job_id for x in h.made])
    rows = [
        Row(
            {
                "what": words.label(m.material_type),
                "number": m.lot_no,
                "result": None,
                "at": _iso(m.at),
                "source": f"{materials[m.import_job_id]}, {words.rows(m.rows)}",
            }
        )
        for m in h.materials
    ]
    for c in h.checks:
        failed = c.result == "fail"
        result = "Failed" if failed else "Passed" if c.result == "pass" else words.label(c.result)
        if c.checked is not None and c.failed is not None:
            result = f"{c.failed:,} of {c.checked:,} failed"
        if failed and c.defect_code:
            result += f", {book.name(c.defect_code) or c.defect_code}"
        rows.append(
            Row(
                {
                    "what": "Check",
                    "number": c.station,
                    "result": result,
                    "at": _iso(c.at),
                    "source": f"{checks[c.import_job_id]}, {words.rows(c.rows)}",
                },
                "result" if failed else None,
            )
        )
    if h.made:
        first = h.made[0]
        seen = [r.source_row for r in h.made if r.source_row is not None]
        rows.append(
            Row(
                {
                    "what": "Dispatch" if first.note else "Finished",
                    "number": first.note,
                    "result": _where(h.made, meaning),
                    "at": _day_of(first.note_at, p) if first.note_at else _iso(first.ts),
                    "source": f"{made[first.import_job_id]}, {words.rows(seen)}"
                    if first.import_job_id
                    else None,
                }
            )
        )
    columns = [
        Column("what", "Record"),
        Column("number", "Number", "code"),
        Column("result", "Result"),
        Column("at", "Time", "time"),
        Column("source", "Source"),
    ]
    return Table("Materials, checks and dispatch", columns, rows, len(rows))


# ---- Question 4: tool changes ----------------------------------------------------------------


async def _tool_changes(p: Plant, ask: Ask) -> Said:
    place = await mesdata.as_written(p.s, p.id, "station", ask.value)
    if place is None:
        return _missing("station or machine", ask.value)
    changes = await mesdata.changes_at(p.s, p.id, place)
    if not changes:
        return Said(place, f"No tool change is recorded at {place}.")
    last = changes[0]
    at = (last.ended_at or last.started_at).astimezone(ZoneInfo(p.time_zone))
    where = last.equipment_id or last.station
    lead = f"The tool at {where} was last changed on {words.day(at.date(), p.year)}, {at:%H:%M}."
    columns = [
        *([Column("station", "Station", "code")] if len({c.station for c in changes}) > 1 else []),
        *([Column("machine", "Machine", "code")] if any(c.equipment_id for c in changes) else []),
        Column("out", "Came out", "code"),
        Column("in", "Went in", "code"),
        Column("at", "Started" if any(c.ended_at for c in changes) else "Time", "time"),
        *([Column("end", "Finished", "time")] if any(c.ended_at for c in changes) else []),
        Column("source", "Source"),
    ]
    rows = await _change_rows(p, changes[:FIRST])
    table = Table("Tool changes", columns, rows, len(changes))
    return Said(place, lead, words.swapped(last.tool_out, last.tool_in), tables=[table])


async def _change_rows(p: Plant, changes: list[mesdata.ChangeRow]) -> list[Row]:
    files = await _sources(p, "change", [c.import_job_id for c in changes])
    return [
        Row(
            {
                "station": c.station,
                "machine": c.equipment_id,
                "out": c.tool_out,
                "in": c.tool_in,
                "at": _iso(c.started_at),
                "end": _iso(c.ended_at),
                "source": f"{files[c.import_job_id]}, {words.rows([c.source_row])}",
            }
        )
        for c in changes
    ]


# ---- Question 5: what failed -----------------------------------------------------------------


async def _codes(s: AsyncSession, plant_id: uuid.UUID, book: masterdata.Defects) -> dict[str, str]:
    """Every way the plant's records write a defect, and the plant's code for it."""
    return {raw: book.code(raw) or raw for raw, _ in await mesdata.defect_codes(s, plant_id)}


async def _failed_in(p: Plant, ask: Ask, book: masterdata.Defects) -> mesdata.FailedIn:
    codes = await _codes(p.s, p.id, book)
    defect = (book.code(ask.value) or ask.value.upper()) if ask.value else None
    return mesdata.FailedIn(*ask.between(p.time_zone), defect, codes)


async def _failures(p: Plant, ask: Ask) -> Said:
    book = await masterdata.defects(p.s, p.id)
    asked = await _failed_in(p, ask, book)
    known = {*asked.codes.values(), *book.names}
    if asked.defect and asked.defect not in known:
        return _missing("defect", ask.value)
    value = asked.defect or ""
    when = words.period(ask.first, ask.last, p.year)
    start, end = asked.start, asked.end
    if not await mesdata.any_checks(p.s, p.id, start, end):
        return Said(value, f"No checks are recorded{when}.")
    found = await mesdata.failures(p.s, p.id, asked)
    name = words.defect(asked.defect, book.name(asked.defect)) if asked.defect else None
    if not found.checks:
        return Said(value, f"Nothing failed{when}.", f"{name}." if name else None)
    unit = "piece" if found.has_lots else "part"
    lead = f"{count(found.pieces, unit)} failed{when}."
    note = None
    if found.uncounted:  # a lot failed, but no file says how many of its pieces did
        some = count(found.uncounted, "lot")
        note = f"{some} failed with no number of pieces, so {'it isn’t' if found.uncounted == 1 else 'they aren’t'} in the count."  # noqa: E501
    by = [
        Place(
            book.name(d.defect) or d.defect or "No defect given",
            d.pieces,
            "" if d.defect is None else d.defect if book.name(d.defect) else "New code, not explained yet",  # noqa: E501
        )
        for d in found.by_defect
    ]  # fmt: skip
    lots = found.has_lots
    columns = [
        Column("number", "Lot" if lots else "Part", "code"),
        Column("at", "Checked", "time"),
        Column("station", "Station"),
        Column("defect", "Defect"),
        *([Column("failed", "Failed")] if lots else []),
        Column("source", "Source"),
    ]
    rows = await _failed_rows(p, asked, book, FIRST, 0)
    return Said(
        value,
        lead,
        f"{name}." if name else None,
        pieces=found.pieces,
        note=note,
        group=None if asked.defect else Group("By defect", by),
        tables=[Table("Failed checks", columns, rows, found.checks)],
    )


async def _failed_rows(
    p: Plant, asked: mesdata.FailedIn, book: masterdata.Defects, limit: int, offset: int
) -> list[Row]:
    found = await mesdata.failure_records(p.s, p.id, asked, limit=limit, offset=offset)
    files = await _sources(p, "check", [r.import_job_id for r in found])
    out = []
    for r in found:
        failed = None if r.failed is None else f"{r.failed:,}"
        if failed and r.checked is not None:
            failed += f" of {r.checked:,}"
        cells = {
            "number": r.serial_no,
            "at": _iso(r.ts),
            "station": r.station,
            "defect": words.defect(r.defect, book.name(r.defect)) if r.defect else "Not given",
            "failed": failed or "Not recorded",
            "source": f"{files[r.import_job_id]}, {words.rows(r.rows)}",
        }
        out.append(Row(cells))
    return out


ANSWERS: dict[str, Callable[[Plant, Ask], Awaitable[Said]]] = {
    "lot_used": _units,
    "history": _history,
    "tool_parts": _units,
    "tool_changes": _tool_changes,
    "failures": _failures,
    "dispatch": _units,
}


# ---- Shared ----------------------------------------------------------------------------------


async def _meanings(p: Plant, places: list[str | None]) -> Meaning:
    return await masterdata.meanings(p.s, p.id, sorted({x for x in places if x}))


async def _sources(p: Plant, kind: str, jobs: list[uuid.UUID | None]) -> dict[uuid.UUID, str]:
    return await ingestion.record_sources(p.s, kind, sorted({j for j in jobs if j}))


def _iso(at: datetime | None) -> str | None:
    return at.isoformat() if at else None


def _day_of(at: datetime, p: Plant) -> str:
    return at.astimezone(ZoneInfo(p.time_zone)).date().isoformat()


def _where(rows: list[mesdata.MadeRow], meaning: Meaning) -> str:
    def name(location: str | None) -> str:
        m = meaning.get(location or "")
        if location is None:
            return "Not recorded"
        return "Customer" if m == "customer" else "Scrapped" if m == "scrapped" else location

    if len(rows) == 1:
        return name(rows[0].location)
    return ", ".join(f"{r.pieces:,} {name(r.location)}" for r in rows)
