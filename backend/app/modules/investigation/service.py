"""Public interface of the investigation module; the only thing other modules may import.

Slice 2: trace the returned parts through the MES data and suggest the suspect range. Numbers
come from code, never from AI. The rule for the suggestion: the shortest unbroken run that holds
every returned part, where a run is all parts between two tool changes on one machine, or one
material lot. The QE confirms it or picks another run. When no run holds every part, the ones that
hold most are listed with the parts they miss, and nothing is suggested: the QE decides (Ingrid's
rule for mixed returns).
"""

import uuid
from collections import Counter
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.core.times import plant_time
from app.modules.investigation import causes
from app.modules.masterdata import service as masterdata
from app.modules.mesdata import service as mes

LOT_WINDOW = timedelta(days=30)


@dataclass(frozen=True, slots=True)
class SerialCheck:
    found: list[str]
    unknown: list[str]
    lines: list[str]
    part_nos: list[str]
    first_at: datetime | None
    last_at: datetime | None
    unit_kind: str = "serial"  # "lot" when the plant data knows these numbers as lots


@dataclass(frozen=True, slots=True)
class Change:
    station: str
    at: datetime
    tool_out: str | None
    tool_in: str | None
    operator_id: str | None
    source_row: int
    equipment_id: str | None = None


@dataclass(frozen=True, slots=True)
class Candidate:
    id: str  # "tool:ST20", "lot:COIL"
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
    started_by: Change | None
    open_end: bool
    missing: list[str] = field(default_factory=list)  # affected parts this run doesn't hold
    made_from: datetime | None = None  # lots: when the first one began; from_ts is when it ended


@dataclass(frozen=True, slots=True)
class Limit:
    station: str
    parameter: str
    unit: str | None
    side: str
    lim: float
    parts: int


@dataclass(frozen=True, slots=True)
class Range:
    candidate: Candidate
    line: str
    returned: int
    parts: int
    out_of_limit: int
    caught_in_house: int
    limits: list[Limit]
    locations: dict[str, int]
    # What the plant's location names mean, when not stock: {"CUSTOMER": "customer"} (ADR-015).
    places: dict[str, str] = field(default_factory=dict)
    limits_set: bool = True  # False: the plant has no limits for these parts, so 0 says nothing
    unit_kind: str = "serial"
    # The lots in the range and where their pieces are; empty for serials.
    units: list[dict[str, Any]] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class Trace:
    check: SerialCheck
    line: str | None
    candidates: list[Candidate] = field(default_factory=list)
    suggested: Range | None = None


def normalise(serials: list[str]) -> list[str]:
    """Trim, upper-case, drop blanks and repeats; keep the pasted order."""
    seen: dict[str, None] = {}
    for s in serials:
        s = s.strip().upper()
        if s:
            seen.setdefault(s, None)
    return list(seen)


async def check_serials(
    session: AsyncSession, plant_id: uuid.UUID, serials: list[str]
) -> SerialCheck:
    serials = normalise(serials)
    found = await mes.find_serials(session, plant_id, serials)
    known = {f.serial_no for f in found}
    times = [f.completed_at for f in found]
    return SerialCheck(
        found=[s for s in serials if s in known],
        unknown=[s for s in serials if s not in known],
        lines=sorted({f.line for f in found}),
        part_nos=sorted({f.part_no for f in found if f.part_no}),
        first_at=min((f.started_at for f in found), default=None),
        last_at=max(times, default=None),
        unit_kind=_kind(found),
    )


def _kind(found: list[mes.SerialFound]) -> str:
    kinds = {f.unit_kind for f in found}
    if len(kinds) > 1:
        raise AppError(
            422,
            "mixed_kinds",
            "Some of these are serials and some are lots. Raise one NCR for each.",
        )
    return kinds.pop() if kinds else "serial"


@dataclass(frozen=True, slots=True)
class DefectRejects:
    import_id: uuid.UUID | None
    defect_code: str
    total: int
    rejects: list[mes.Reject]


async def defect_rejects(
    session: AsyncSession,
    plant_id: uuid.UUID,
    defect_code: str,
    *,
    import_id: uuid.UUID | None = None,
    limit: int = 500,
) -> DefectRejects:
    """The parts the plant's own inspections rejected for this defect: the serials to start an
    NCR from when the person has just added the MES export."""
    job, total, rows = await mes.rejects(
        session,
        plant_id,
        await _written(session, plant_id, defect_code) or [],
        import_job_id=import_id,
        limit=limit,
    )
    return DefectRejects(import_id=job, defect_code=defect_code, total=total, rejects=rows)


async def _written(
    session: AsyncSession, plant_id: uuid.UUID, code: str | None
) -> list[str] | None:
    """An NCR raised with "CRACKED" counts CRK-01 once the plant says they are the same."""
    return (await masterdata.defects(session, plant_id)).written(code) if code else None


def _label(run: mes.Run) -> str:
    if run.kind == "tool":
        return f"Tool {run.value} at {run.key}"
    return f"{run.key.capitalize()} lot {run.value}"


def _ours(c: mes.ToolChange, run: mes.Run) -> bool:
    """Was this tool change on the run's machine? Same rule as trace.tool_runs."""
    if c.equipment_id and run.key != run.station:
        return c.equipment_id == run.key
    return c.station == run.station


def _candidate(
    run: mes.Run, changes: list[mes.ToolChange], time_zone: str, *, lots: bool, several: bool
) -> Candidate:
    part = "lot" if lots else "part"
    started: Change | None = None
    open_end = True
    if run.kind == "tool":
        at_station = [c for c in changes if _ours(c, run)]
        before = [c for c in at_station if c.at <= run.from_ts]
        started = Change(**asdict(before[-1])) if before else None
        open_end = not any(c.at > run.to_ts for c in at_station)
        start = (
            f"Starts at the first {part} on {run.key} after the tool change "
            f"{started.tool_out} → {started.tool_in} ({plant_time(started.at, time_zone)})"
            if started
            else f"Starts at the first {part} on {run.key} in your data"
        )
        end = (
            f"ends at the last {part} loaded; there is no later tool change in your data"
            if open_end
            else f"ends at the last {part} before the next tool change"
        )
        reason = f"{start} and {end}."
        if lots:
            reason += " A lot that was running when the tool changed is included whole."
    elif lots:
        reason = (
            f"{'Most' if run.missing else 'All'} returned lots used {run.key.lower()} lot "
            f"{run.value}; the range is every lot made with it."
        )
    else:
        reason = (
            f"{'Most returned parts' if run.missing else 'Every returned part'} used "
            f"{run.key.lower()} lot {run.value}; the range is the whole unbroken run of that lot."
        )
    return Candidate(
        id=f"{run.kind}:{run.key}" + (f":{run.value}" if several else ""),
        kind=run.kind,
        key=run.key,
        value=run.value,
        label=_label(run),
        reason=reason,
        parts=run.parts,
        from_ts=run.from_ts,
        to_ts=run.to_ts,
        first_serial=run.first_serial,
        last_serial=run.last_serial,
        started_by=started,
        open_end=open_end,
        missing=run.missing,
        made_from=run.made_from,
    )


async def _profile(
    session: AsyncSession,
    plant_id: uuid.UUID,
    line: str,
    cand: Candidate,
    returned: int,
    defect_code: str | None,
    unit_kind: str,
) -> Range:
    run = mes.Run(
        cand.kind,
        cand.key,
        cand.value,
        cand.parts,
        cand.from_ts,
        cand.to_ts,
        cand.first_serial,
        cand.last_serial,
    )
    p = await mes.range_profile(
        session,
        plant_id,
        line,
        run,
        defect_codes=await _written(session, plant_id, defect_code),
        limits=await masterdata.limits(session, plant_id),
    )
    return Range(
        candidate=replace(cand, parts=p["parts"], made_from=p["made_from"]),
        line=line,
        returned=returned,
        parts=p["parts"],
        out_of_limit=p["out_of_limit"],
        caught_in_house=p["caught_in_house"],
        limits=[
            Limit(**{**r, "lim": float(r["lim"]), "parts": int(r["parts"])}) for r in p["limits"]
        ],
        locations=p["locations"],
        places=await masterdata.places(session, plant_id, list(p["locations"])),
        limits_set=p["limits_set"],
        unit_kind=unit_kind,
        units=p["units"],
    )


async def trace(
    session: AsyncSession,
    plant_id: uuid.UUID,
    serials: list[str],
    defect_code: str | None,
    time_zone: str,
    pick: str | None = None,
    since: tuple[datetime, str] | None = None,
) -> Trace:
    """Check the serials, list every run that holds all the known ones, and profile the
    suggested run (or `pick`, a candidate id). A run that misses a part is never suggested, only
    shown: it has to be picked."""
    check = await check_serials(session, plant_id, serials)
    if not check.found or len(check.lines) != 1:
        return Trace(check=check, line=check.lines[0] if len(check.lines) == 1 else None)
    line = check.lines[0]
    runs = await mes.runs_containing(session, plant_id, line, check.found)
    changes = await mes.tool_changes(session, plant_id, line)
    names = Counter((r.kind, r.key) for r in runs)
    candidates = [
        _candidate(
            r, changes, time_zone, lots=check.unit_kind == "lot", several=names[r.kind, r.key] > 1
        )
        for r in runs
    ]
    if since:  # an NCR raised from a drift warning: the drift's start comes first
        drift = await _from_drift(session, plant_id, line, check.found, since, time_zone)
        candidates = ([drift] if drift else []) + candidates
    whole = [c for c in candidates if not c.missing]
    chosen = next((c for c in candidates if c.id == pick), whole[0] if whole else None)
    suggested = (
        await _profile(
            session, plant_id, line, chosen, len(check.found), defect_code, check.unit_kind
        )
        if chosen
        else None
    )
    return Trace(check=check, line=line, candidates=candidates, suggested=suggested)


async def _from_drift(
    session: AsyncSession,
    plant_id: uuid.UUID,
    line: str,
    found: list[str],
    since: tuple[datetime, str],
    time_zone: str,
) -> Candidate | None:
    """Every part finished since the drift began. A tool run near it may have nothing to do with
    the measurement that drifted (a screw bit and a press force), so the drift's own start is the
    suggestion, and the runs stay as other choices."""
    at, says = since
    run = await mes.completed_run(session, plant_id, line, at, datetime.now(UTC))
    if run is None:
        return None
    parts = {f.serial_no: f for f in await mes.find_serials(session, plant_id, found)}
    missing = sorted(s for s, f in parts.items() if f.completed_at < at)
    return Candidate(
        id="drift",
        kind=run.kind,
        key=run.key,
        value=run.value,
        label=says,
        reason=(
            f"Starts when the drift began ({plant_time(at, time_zone)}) and ends at the last part "
            "loaded."
        ),
        parts=run.parts,
        from_ts=run.from_ts,
        to_ts=run.to_ts,
        first_serial=run.first_serial,
        last_serial=run.last_serial,
        started_by=None,
        open_end=True,
        missing=missing,
    )


@dataclass(frozen=True, slots=True)
class ManualRange:
    """Where a person says the suspect range starts and ends: two serials or two times."""

    from_serial: str | None = None
    to_serial: str | None = None
    from_ts: datetime | None = None
    to_ts: datetime | None = None
    reason: str = ""


async def manual_range(
    session: AsyncSession,
    plant_id: uuid.UUID,
    serials: list[str],
    defect_code: str | None,
    spec: ManualRange,
) -> Range:
    """The range a person set, for when no tool run or lot fits. It is every part that finished
    the line between the two ends, and it must hold every affected part: a range that leaves a
    known bad part out would let suspect stock ship."""
    check = await check_serials(session, plant_id, serials)
    if check.unknown or len(check.lines) != 1:
        raise AppError(
            409, "not_traceable", "Every affected serial must be in the plant data, on one line."
        )
    line = check.lines[0]
    if spec.from_serial and spec.to_serial:
        ends = normalise([spec.from_serial, spec.to_serial])
        known = {
            f.serial_no: f
            for f in await mes.find_serials(session, plant_id, ends)
            if f.line == line
        }
        missing = [e for e in ends if e not in known]
        if missing:
            raise AppError(
                422,
                "unknown_serials",
                f"{' and '.join(missing)} not found"
                + (f" on line {line}." if mes.named_line(line) else "."),
                {"unknown": missing},
            )
        # Serials given the wrong way round still name the same two ends.
        start = min(f.started_at for f in known.values())
        end = max(f.completed_at for f in known.values())
    elif spec.from_ts and spec.to_ts:
        start, end = spec.from_ts, spec.to_ts
        if start > end:
            raise AppError(422, "bad_range", "The range ends before it starts.")
    else:
        raise AppError(422, "bad_range", "Give both ends: two serials, or two times.")
    outside = [
        f.serial_no
        for f in await mes.find_serials(session, plant_id, check.found)
        if f.completed_at < start or f.started_at > end
    ]
    if outside:
        shown = ", ".join(sorted(outside)[:5]) + (" …" if len(outside) > 5 else "")
        raise AppError(
            422,
            "range_misses_parts",
            f"{len(outside)} affected part{'s are' if len(outside) != 1 else ' is'} outside this "
            f"range: {shown}. Make it wider.",
            {"outside": outside},
        )
    run = await mes.completed_run(session, plant_id, line, start, end)
    if run is None:  # can't happen while the affected parts are inside; keeps the type honest
        raise AppError(422, "bad_range", "No parts were made in that range.")
    reason = spec.reason.strip()
    cand = Candidate(
        id="manual",
        kind=run.kind,
        key=run.key,
        value=run.value,
        label="Set by hand",
        reason=f"Set by hand: {reason.rstrip('.')}." if reason else "Set by hand.",
        parts=run.parts,
        from_ts=run.from_ts,
        to_ts=run.to_ts,
        first_serial=run.first_serial,
        last_serial=run.last_serial,
        started_by=None,
        open_end=False,
    )
    return await _profile(
        session, plant_id, line, cand, len(check.found), defect_code, check.unit_kind
    )


def to_json(value: Any) -> Any:
    """A dataclass tree as JSON-ready data (datetimes as ISO strings), for freezing on an NCR."""
    if hasattr(value, "__dataclass_fields__"):
        value = asdict(value)
    if isinstance(value, dict):
        return {k: to_json(v) for k, v in value.items()}
    if isinstance(value, list):
        return [to_json(v) for v in value]
    if isinstance(value, datetime):
        return value.isoformat()
    return value


async def find_causes(
    session: AsyncSession,
    plant_id: uuid.UUID,
    line: str,
    serials: list[str],
    defect_code: str | None,
    containment: dict[str, Any],
    time_zone: str,
) -> dict[str, Any]:
    """Slice 3: rank the factors that separate the bad parts from the good ones (causes.rank),
    comparing the confirmed suspect range with the same length of production before it."""
    c = containment["candidate"]
    start, end = datetime.fromisoformat(c["from_ts"]), datetime.fromisoformat(c["to_ts"])
    lots = containment.get("unit_kind") == "lot"
    # A lot is one observation however many pieces it holds, so lots need a longer look back.
    win_from = start - (max(end - start, LOT_WINDOW) if lots else end - start)
    rows = await mes.window(
        session, plant_id, line, win_from, end, await masterdata.limits(session, plant_id)
    )
    codes = await masterdata.defects(session, plant_id)
    for q in rows["checks"]:
        q["defect_code"] = codes.code(q["defect_code"] or "") or q["defect_code"]
    name = codes.name(defect_code)
    found = causes.rank(
        rows,
        serials,
        codes.code(defect_code or "") or defect_code,
        time_zone,
        f'the defect "{name}"' if name else "the defect",
        unit="lot" if lots else "part",
    )
    found["window"] = {"from_ts": win_from.isoformat(), "to_ts": end.isoformat()}
    found["range"] = {"from_ts": c["from_ts"], "to_ts": c["to_ts"], "label": c.get("label")}
    return found
