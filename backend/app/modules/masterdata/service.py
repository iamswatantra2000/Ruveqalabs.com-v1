"""Public interface of the masterdata module; the only thing other modules may import.

Plant settings (ADR-015): what one plant's location names, defect codes, limits, serials and staff
IDs mean. Only the time zone is required; everything else has a safe answer when it isn't set. The
plant's own file fills most of it: the names in it that nobody has explained yet are listed.
"""

import re
import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from functools import cache
from typing import Any, NoReturn
from zoneinfo import available_timezones

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.modules.audit import service as audit
from app.modules.identity.service import Actor, context_of
from app.modules.masterdata import repository
from app.modules.masterdata.models import DefectCode, ProcessLimit, StockLocation
from app.modules.mesdata import service as mes
from app.modules.tenancy import service as tenancy

# ---- What the other modules ask -------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Defects:
    """One plant's defect codes. A code nobody has explained yet stands for itself."""

    names: dict[str, str] = field(default_factory=dict)  # code -> name
    words: dict[str, str] = field(default_factory=dict)  # lower-case text in files -> code

    def code(self, text: str) -> str | None:
        """The known code this text means, or None."""
        t = text.strip()
        return t.upper() if t.upper() in self.names else self.words.get(t.lower())

    def written(self, code: str) -> list[str]:
        """Every way the plant's files write this defect: {"CRK-01", "CRACKED", "CRACK"}. Records
        loaded before a word was explained keep that word as their code."""
        known = self.code(code) or code
        return sorted({known, *(w.upper() for w, c in self.words.items() if c == known)})

    def name(self, code: str | None) -> str | None:
        return self.names.get(self.code(code) or "") if code else None


async def defects(session: AsyncSession, plant_id: uuid.UUID) -> Defects:
    return (await defects_by_plant(session, [plant_id])).get(plant_id, Defects())


async def defects_by_plant(
    session: AsyncSession, plant_ids: list[uuid.UUID]
) -> dict[uuid.UUID, Defects]:
    out: dict[uuid.UUID, Defects] = {}
    for d in await repository.defects(session, plant_ids):
        book = out.setdefault(d.plant_id, Defects())
        book.names[d.code] = d.name
        for w in (d.name.lower(), *d.words):
            book.words.setdefault(w, d.code)
    return out


async def places(session: AsyncSession, plant_id: uuid.UUID, names: list[str]) -> dict[str, str]:
    """The names that don't mean stock: {"CUSTOMER": "customer", "RJ-BIN": "scrapped"}. A name
    nobody has explained is left out, so its parts still get sorted (ADR-014)."""
    known = {_key(x.name): x.meaning for x in await repository.locations(session, plant_id)}
    found = {n: known.get(_key(n), "stock") for n in names}
    return {n: m for n, m in found.items() if m != "stock"}


async def meanings(
    session: AsyncSession, plant_id: uuid.UUID, names: list[str]
) -> dict[str, str | None]:
    """What each name means: "stock", "customer", "scrapped", or None when nobody has explained it.
    Unlike `places`, for screens that must not claim more than the plant said."""
    known = {_key(x.name): x.meaning for x in await repository.locations(session, plant_id)}
    return {n: known.get(_key(n)) for n in names}


async def limits(session: AsyncSession, plant_id: uuid.UUID) -> list[mes.LimitFor]:
    return [
        mes.LimitFor(x.part_no, x.station, x.parameter, x.unit, x.low, x.high)
        for x in await repository.limits(session, plant_id)
    ]


# Floor, not a setting: IDs of this shape are masked at every plant, on top of its own.
COMMON_STAFF_ID = r"(?:OP|QE|SV|AD|QH)\d{2,}"


def staff_pattern(example: str | None, seen: list[str]) -> re.Pattern[str]:
    """Matches staff IDs: the plant's own format, and every ID in its data (longest first). It
    matches too much rather than too little: what it masks is put back after the AI answers."""
    parts = [re.escape(x) for x in sorted(seen, key=len, reverse=True) if not _tiny(x)]
    parts.append(COMMON_STAFF_ID)
    if example and any(c.isdigit() for c in example):
        letters = any(c.isalpha() for c in example)

        def run(m: re.Match[str]) -> str:
            n = len(m.group(0))
            return r"\d{2,}" if letters and n > 1 else r"\d" if n == 1 else rf"\d{{{n}}}"

        parts.append(re.sub(r"\d+", run, re.sub(r"([^\w])", r"\\\1", example)))
    return re.compile(rf"(?<![\w-])(?:{'|'.join(parts)})(?![\w]|-\w)", re.IGNORECASE)


def _tiny(staff_id: str) -> bool:
    """ "7" names nobody, and masking it would hide every 7 in the text."""
    return staff_id.isdigit() and len(staff_id) < 3


async def staff_ids(session: AsyncSession, plant_id: uuid.UUID) -> re.Pattern[str]:
    (plant,) = await tenancy.plants(session, [plant_id])
    return staff_pattern(plant.staff_id_example, await mes.staff_ids(session, plant_id))


@dataclass(frozen=True, slots=True)
class NewNames:
    locations: int
    defects: int


async def new_names(sessions: Sessions, actor: Actor, plant_id: uuid.UUID) -> NewNames:
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        return NewNames(
            sum(x.meaning is None for x in await _locations(s, plant_id)),
            sum(x.name is None for x in await _defects(s, plant_id)),
        )


async def defect_choices(
    sessions: Sessions, actor: Actor, plant_id: uuid.UUID
) -> list["DefectSeen"]:
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        return await _defects(s, plant_id)


# ---- The settings screens -------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class LocationSeen:
    name: str
    meaning: str | None
    parts: int


@dataclass(frozen=True, slots=True)
class DefectSeen:
    code: str
    name: str | None
    parts: int


@dataclass(frozen=True, slots=True)
class LimitInfo:
    id: uuid.UUID | None
    part_no: str
    station: str
    parameter: str
    unit: str | None
    low: float | None
    high: float | None


@dataclass(frozen=True, slots=True)
class Settings:
    plant_id: uuid.UUID
    plant_name: str
    time_zone: str
    time_zone_locked: bool
    locations: list[LocationSeen]
    defects: list[DefectSeen]
    limits: list[LimitInfo]
    serial_example: str | None
    staff_id_example: str | None
    parts: list[str]
    measured: list[mes.Measured]


def _key(name: str) -> str:
    return name.strip().lower()


async def _locations(s: AsyncSession, plant_id: uuid.UUID) -> list[LocationSeen]:
    """Every name in the data or in the settings; the unexplained first, then the most parts."""
    known = {_key(x.name): x for x in await repository.locations(s, plant_id)}
    out: dict[str, LocationSeen] = {}
    for name, parts in await mes.locations(s, plant_id):
        row = known.get(_key(name))
        before = out.get(_key(name))
        out[_key(name)] = LocationSeen(
            row.name if row else before.name if before else name,
            row.meaning if row else None,
            parts + (before.parts if before else 0),
        )
    for k, x in known.items():
        out.setdefault(k, LocationSeen(x.name, x.meaning, 0))
    return sorted(out.values(), key=lambda x: (x.meaning is not None, -x.parts, x.name))


async def _defects(s: AsyncSession, plant_id: uuid.UUID) -> list[DefectSeen]:
    book = await defects(s, plant_id)
    parts: dict[str, int] = {}
    for raw, n in await mes.defect_codes(s, plant_id):
        code = book.code(raw) or raw
        parts[code] = parts.get(code, 0) + n
    rows = [DefectSeen(c, book.names.get(c), parts.get(c, 0)) for c in book.names | parts]
    return sorted(rows, key=lambda x: (x.name is not None, -x.parts, x.code))


async def settings(sessions: Sessions, actor: Actor, plant_id: uuid.UUID) -> Settings:
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        (plant,) = await tenancy.plants(s, [plant_id])
        return Settings(
            plant_id=plant.id,
            plant_name=plant.name,
            time_zone=plant.time_zone,
            time_zone_locked=await mes.has_data(s, plant_id),
            locations=await _locations(s, plant_id),
            defects=await _defects(s, plant_id),
            limits=[_limit(x) for x in await repository.limits(s, plant_id)],
            serial_example=plant.serial_example,
            staff_id_example=plant.staff_id_example,
            parts=await mes.part_nos(s, plant_id),
            measured=await mes.measured(s, plant_id),
        )


def _limit(x: ProcessLimit) -> LimitInfo:
    return LimitInfo(x.id, x.part_no, x.station, x.parameter, x.unit, x.low, x.high)


async def _save(
    s: AsyncSession,
    actor: Actor,
    plant_id: uuid.UUID,
    what: str,
    changes: list[dict[str, Any]],
    ip: str | None,
) -> None:
    if changes:
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=plant_id,
            action=f"plant.{what}_set",
            entity_type="plant",
            entity_id=plant_id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"changes": changes},
            ip=ip,
        )


@cache
def _zones() -> frozenset[str]:
    return frozenset(available_timezones())


async def set_time_zone(
    sessions: Sessions, actor: Actor, plant_id: uuid.UUID, time_zone: str, *, ip: str | None
) -> None:
    actor.check_plant(plant_id)
    if time_zone not in _zones():
        raise AppError(422, "unknown_time_zone", "Pick a time zone from the list.")
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        plant = await tenancy.lock_plant(s, plant_id, to_change=True)
        if plant.time_zone == time_zone:
            return
        if await mes.has_data(s, plant_id):
            raise AppError(
                409,
                "time_zone_locked",
                "This plant has data, and its times were read in the current time zone. "
                "Undo the imports first.",
            )
        await tenancy.update_plant(s, plant_id, time_zone=time_zone)
        change = {"before": plant.time_zone, "after": time_zone}
        await _save(s, actor, plant_id, "time_zone", [change], ip)


async def set_ids(
    sessions: Sessions,
    actor: Actor,
    plant_id: uuid.UUID,
    *,
    serial_example: str | None,
    staff_id_example: str | None,
    ip: str | None,
) -> None:
    actor.check_plant(plant_id)
    serial = (serial_example or "").upper() or None
    staff = staff_id_example or None
    if serial and not any(c.isdigit() for c in serial):
        raise AppError(422, "no_digits", "Type one real serial, with its number.")
    if staff and not any(c.isdigit() for c in staff):
        raise AppError(422, "no_digits", "Type one real staff ID, with its number.")
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        plant = await tenancy.lock_plant(s, plant_id, to_change=True)
        await tenancy.update_plant(s, plant_id, serial_example=serial, staff_id_example=staff)
        pairs = (
            ("serial", plant.serial_example, serial),
            ("staff_id", plant.staff_id_example, staff),
        )
        changes = [{"what": w, "before": b, "after": a} for w, b, a in pairs if b != a]
        await _save(s, actor, plant_id, "ids", changes, ip)


async def serial_fit(
    sessions: Sessions, actor: Actor, plant_id: uuid.UUID, example: str
) -> tuple[int, int]:
    """How many of the plant's serials are written like this example, so a wrong one shows before
    it blocks the next import. Same rule as ingestion's serial_problem."""
    actor.check_plant(plant_id)
    pattern = "^" + re.sub(r"\d", r"\\d", re.escape(example.strip().upper())) + "$"
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        return await mes.serials_like(s, plant_id, pattern)


async def set_locations(
    sessions: Sessions,
    actor: Actor,
    plant_id: uuid.UUID,
    items: list[tuple[str, str]],
    *,
    ip: str | None,
) -> None:
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        await tenancy.lock_plant(s, plant_id, to_change=True)
        known = {_key(x.name): x for x in await repository.locations(s, plant_id)}
        changes = []
        for name, meaning in items:
            row = known.get(_key(name))
            before = row.meaning if row else None
            if before == meaning:
                continue
            if row is None:
                row = known[_key(name)] = StockLocation(
                    tenant_id=actor.tenant_id, plant_id=plant_id, name=name.strip()
                )
                s.add(row)
            row.meaning, row.updated_at = meaning, datetime.now(UTC)
            changes.append({"name": row.name, "before": before, "after": meaning})
        await _save(s, actor, plant_id, "locations", changes, ip)


async def set_defects(
    sessions: Sessions,
    actor: Actor,
    plant_id: uuid.UUID,
    items: list[tuple[str, str]],
    *,
    ip: str | None,
) -> None:
    """Name codes. An unexplained code given a name another code has is the same defect written
    differently ("CRACKED" named "Crack"): its parts are counted under that code from now on."""
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        await tenancy.lock_plant(s, plant_id, to_change=True)
        rows = {d.code: d for d in await repository.defects(s, [plant_id])}
        changes: list[dict[str, Any]] = []
        for raw, name in items:
            code = raw.strip().upper()
            row = rows.get(code)
            before = row.name if row else None
            if before == name:
                continue
            others = (d for d in rows.values() if d is not row)
            same = next((d for d in others if _key(d.name) == _key(name)), None)
            if same is not None:
                if row is not None:
                    raise AppError(422, "name_taken", f"{same.code} is already called {same.name}.")
                same.words = sorted({*same.words, code.lower()})
                same.updated_at = datetime.now(UTC)
                changes.append({"code": code, "before": None, "same_as": same.code})
                continue
            if row is None:
                row = rows[code] = DefectCode(
                    tenant_id=actor.tenant_id, plant_id=plant_id, code=code, words=[]
                )
                s.add(row)
            row.name, row.updated_at = name, datetime.now(UTC)
            changes.append({"code": code, "before": before, "after": name})
        await _save(s, actor, plant_id, "defects", changes, ip)


async def set_limits(
    sessions: Sessions,
    actor: Actor,
    plant_id: uuid.UUID,
    items: list[LimitInfo],
    removed: list[uuid.UUID],
    *,
    ip: str | None,
) -> None:
    """Limits are read with the data, so parts already loaded are judged by the new ones too. An
    NCR that is already contained keeps the counts it was contained with."""
    actor.check_plant(plant_id)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        await tenancy.lock_plant(s, plant_id, to_change=True)
        rows = {x.id: x for x in await repository.limits(s, plant_id)}
        changes: list[dict[str, Any]] = []
        for gone in removed:
            row = rows.pop(gone, None)
            if row is not None:
                changes.append({"before": _values(row), "after": None})
                await s.delete(row)
        for x in items:
            row = rows.get(x.id) if x.id else None
            if x.id and row is None:
                _gone(x)
            if x.low is None and x.high is None:
                raise AppError(422, "no_limit", f"Give {_what(x)} a lowest or a highest value.")
            if x.low is not None and x.high is not None and x.low > x.high:
                raise AppError(422, "low_over_high", f"{_what(x)}: the lowest is over the highest.")
            before = _values(row) if row else None
            if row is None:
                row = ProcessLimit(id=uuid.uuid4(), tenant_id=actor.tenant_id, plant_id=plant_id)
                s.add(row)
                rows[row.id] = row
            row.part_no, row.station, row.parameter = x.part_no, x.station, x.parameter
            row.unit, row.low, row.high = x.unit or None, x.low, x.high
            if _values(row) != before:
                row.updated_at = datetime.now(UTC)
                changes.append({"before": before, "after": _values(row)})
        seen: set[tuple[str, ...]] = set()
        for r in rows.values():
            k = tuple(mes.limit_key(v) for v in (r.part_no, r.station, r.parameter))
            if k in seen:
                raise AppError(422, "listed_twice", f"{_what(r)} is listed twice. Keep one row.")
            seen.add(k)
        await _save(s, actor, plant_id, "limits", changes, ip)


def _gone(x: LimitInfo) -> NoReturn:
    raise AppError(409, "limit_gone", f"Someone else removed {_what(x)}. Reload the page.")


def _what(x: LimitInfo | ProcessLimit) -> str:
    return f"{x.parameter.replace('_', ' ')} at {x.station} for {x.part_no}"


def _values(x: ProcessLimit) -> dict[str, Any]:
    return {k: getattr(x, k) for k in ("part_no", "station", "parameter", "unit", "low", "high")}
