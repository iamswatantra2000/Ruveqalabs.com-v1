"""Public interface of the studio module; the only thing other modules may import.

Phase 1 of docs/plans/rlabs-studio-development-plan.md: a plant's process file becomes one graph
per station (ADR-020), code finds what looks wrong, and code puts it in plain words. Findings are
worked out on reading, so a better rule shows at once on every saved version. Nothing here writes
to a plant's MES.
"""

import csv
import hashlib
import io
import json
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import PurePath
from zoneinfo import ZoneInfo

import anyio

from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.core.storage import ObjectStore
from app.modules.audit import service as audit
from app.modules.identity.service import Actor, context_of
from app.modules.studio import readers, repository, words
from app.modules.studio.checks import Finding, find
from app.modules.studio.compare import Change, Comparison, compare
from app.modules.studio.graph import Link, Station
from app.modules.studio.models import StudioPartSet, StudioVersion
from app.modules.studio.readers import past_parts
from app.modules.studio.replay import Part, Reading, Result, Run
from app.modules.tenancy import service as tenancy

MAX_FILE_MB = 5

SHOWN = 50  # changed parts listed on the screen; the download has every part
MAX_MARKS = 100  # holds drawn on a line

NOT_FOUND = AppError(404, "process_not_found", "This process isn't here, or you can't see it.")


@dataclass(frozen=True, slots=True)
class Loaded:
    process_id: uuid.UUID
    line: str
    code: str
    name: str
    version: int
    steps: int
    new: bool  # False: Studio already had exactly this version


@dataclass(frozen=True, slots=True)
class StationRow:
    process_id: uuid.UUID
    code: str
    name: str
    version: int
    steps: int
    findings: int
    not_read: int
    versions: int


@dataclass(frozen=True, slots=True)
class LineRow:
    plant_id: uuid.UUID
    plant_code: str
    line: str
    stations: list[StationRow]


@dataclass(frozen=True, slots=True)
class StepView:
    id: str
    kind: str
    title: str
    detail: str
    says: list[str]
    settings: dict[str, str]
    reads: list[str]
    writes: list[str]
    operator_sees: str | None


@dataclass(frozen=True, slots=True)
class Use:
    step_id: str
    how: str  # "set", "add", "back" or "read"


@dataclass(frozen=True, slots=True)
class ValueView:
    name: str
    label: str
    unit: str
    type: str
    changed_by: list[Use]
    used_by: list[Use]


@dataclass(frozen=True, slots=True)
class VersionRow:
    id: uuid.UUID
    number: int
    file_name: str
    created_at: datetime


@dataclass(frozen=True, slots=True)
class PastParts:
    file_name: str
    parts: int
    first_at: datetime
    last_at: datetime
    values: list[str]


@dataclass(frozen=True, slots=True)
class StationView:
    process_id: uuid.UUID
    plant_id: uuid.UUID
    plant_code: str
    line: str
    code: str
    name: str
    version: VersionRow
    versions: list[VersionRow]
    steps: list[StepView]
    links: list[Link]
    values: list[ValueView]
    findings: list[Finding]
    not_read: list[str]
    past_parts: PastParts | None
    time_zone: str


@dataclass(frozen=True, slots=True)
class Moment:
    serial: str
    at: datetime


@dataclass(frozen=True, slots=True)
class Side:
    """One of the two versions, and how it ran the past parts."""

    version: VersionRow
    label: str
    made: int | None
    stopped: Moment | None
    holds: list[Moment]
    hold_count: int


@dataclass(frozen=True, slots=True)
class ChangedPart:
    serial: str
    at: datetime
    readings: dict[str, Reading]
    before: bool | None  # passed
    after: bool | None


@dataclass(frozen=True, slots=True)
class ChangeView:
    kind: str
    title: str
    before: str | None
    after: str | None
    step_id: str | None
    side: str
    effect: str | None
    tone: str
    parts: list[ChangedPart]
    parts_total: int


@dataclass(frozen=True, slots=True)
class CompareView:
    process_id: uuid.UUID
    plant_code: str
    line: str
    code: str
    name: str
    time_zone: str
    before: Side
    after: Side
    verdict: str
    title: str
    why: str | None
    fix: list[str]
    to_check: list[str]
    changes: list[ChangeView]
    past_parts: PastParts | None


async def load(
    sessions: Sessions,
    store: ObjectStore,
    actor: Actor,
    *,
    plant_id: uuid.UUID,
    file_name: str,
    data: bytes,
    ip: str | None,
) -> list[Loaded]:
    """Read a process file and save each station's version. All of the file or none of it.
    `actor` must come from require(Action.EDIT_PROCESS)."""
    actor.check_plant(plant_id)
    stations = readers.read(data)
    name = PurePath(file_name).name[:200] or "process.xml"
    sha = hashlib.sha256(data).hexdigest()
    # Named by its content: the same file again overwrites itself with the same bytes.
    key = f"{actor.tenant_id}/{plant_id}/studio/{sha}.xml"
    await store.put(key, data, "application/octet-stream")

    out = []
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        for st in stations:
            process_id = await repository.process_for(
                s, actor.tenant_id, plant_id, st.line, st.code
            )
            version_id = await repository.add_version(
                s,
                tenant_id=actor.tenant_id,
                plant_id=plant_id,
                process_id=process_id,
                number=st.version,
                name=st.name,
                fingerprint=st.fingerprint(),
                graph=st.to_dict(),
                file_name=name,
                storage_key=key,
                created_by=actor.user_id,
            )
            out.append(
                Loaded(
                    process_id, st.line, st.code, st.name, st.version, len(st.steps),
                    version_id is not None,
                )
            )  # fmt: skip
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=plant_id,
            action="studio.file_loaded",
            entity_type="studio_file",
            actor_type="user",
            actor_id=actor.user_id,
            data={
                "file_name": name,
                "sha256": sha,
                "new": [f"{x.code} v{x.version}" for x in out if x.new],
                "known": sum(not x.new for x in out),
            },
            ip=ip,
        )
    return out


async def lines(sessions: Sessions, actor: Actor) -> list[LineRow]:
    """Every line with its stations, each at its highest version."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        plants = {p.id: p for p in await tenancy.plants(s, list(actor.plant_ids))}
        rows = await repository.newest(s, actor.plant_ids)
        versions = await repository.version_counts(s, actor.plant_ids)
    out: dict[tuple[uuid.UUID, str], LineRow] = {}
    for p, v in rows:
        g = Station.from_dict(v.graph)
        line = out.setdefault(
            (p.plant_id, p.line), LineRow(p.plant_id, plants[p.plant_id].code, p.line, [])
        )
        line.stations.append(
            StationRow(
                p.id,
                p.station,
                v.name,
                v.number,
                len(g.steps),
                len(find(g)),
                len(g.not_read),
                versions[p.id],
            )  # fmt: skip
        )
    return sorted(out.values(), key=lambda x: (x.plant_code, x.line))


def _version(v: StudioVersion) -> VersionRow:
    return VersionRow(v.id, v.number, v.file_name, v.created_at)


def _values(g: Station) -> list[ValueView]:
    return [
        ValueView(
            v.name, words.label(v.name), words.unit(v.name), v.type,
            [Use(s.id, how) for s in g.steps for n, how in s.writes if n == v.name],
            # A step that only adds to it is already under "changed by".
            [
                Use(s.id, "read")
                for s in g.steps
                if v.name in s.reads and (v.name, "add") not in s.writes
            ],
        )
        for v in g.values
    ]  # fmt: skip


async def station(
    sessions: Sessions, actor: Actor, process_id: uuid.UUID, version_id: uuid.UUID | None
) -> StationView:
    """One station explained, at its highest version or the one asked for."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        p = await repository.process(s, actor.plant_ids, process_id)
        if p is None:
            raise NOT_FOUND
        versions = await repository.versions(s, process_id)
        past = await repository.part_set(s, process_id)
        (plant,) = await tenancy.plants(s, [p.plant_id])
    shown = next((v for v in versions if version_id in (None, v.id)), None)
    if shown is None:
        raise NOT_FOUND
    g = Station.from_dict(shown.graph)
    return StationView(
        process_id=p.id,
        plant_id=p.plant_id,
        plant_code=plant.code,
        line=p.line,
        code=p.station,
        name=shown.name,
        version=_version(shown),
        versions=[_version(v) for v in versions],
        steps=[
            StepView(
                x.id, x.kind, x.title, words.detail(x), words.says(g, x), x.settings,
                list(x.reads), list(dict.fromkeys(n for n, _ in x.writes)), words.operator_sees(x),
            )
            for x in g.steps
        ],
        links=list(g.links),
        values=_values(g),
        findings=find(g),
        not_read=list(g.not_read),
        past_parts=_past(past),
        time_zone=plant.time_zone,
    )  # fmt: skip


def _past(p: StudioPartSet | None) -> PastParts | None:
    if p is None:
        return None
    return PastParts(p.file_name, p.parts, p.first_at, p.last_at, list(p.columns))


async def load_past_parts(
    sessions: Sessions,
    actor: Actor,
    process_id: uuid.UUID,
    *,
    file_name: str,
    data: bytes,
    ip: str | None,
) -> PastParts:
    """Past parts of one station, from a CSV. `actor`: from require(Action.EDIT_PROCESS)."""
    ctx = context_of(actor.session)
    async with tenant_transaction(sessions, ctx) as s:
        p = await repository.process(s, actor.plant_ids, process_id)
        if p is None:
            raise NOT_FOUND
        versions = [Station.from_dict(v.graph) for v in await repository.versions(s, process_id)]
        (plant,) = await tenancy.plants(s, [p.plant_id])
    # What a part brings: what a scan, a read or a person sets. Counters are the station's own.
    wanted = {x.settings["sets"] for g in versions for x in g.steps if "sets" in x.settings}
    parts, columns = await anyio.to_thread.run_sync(past_parts.read, data, plant.time_zone, wanted)
    body = {
        "serial": [x.serial for x in parts],
        "at": [x.at.isoformat() for x in parts],
        "values": {c: [x.values[c] for x in parts] for c in columns},
    }
    name = PurePath(file_name).name[:200] or "parts.csv"
    async with tenant_transaction(sessions, ctx) as s:
        await repository.add_part_set(
            s,
            tenant_id=actor.tenant_id,
            plant_id=p.plant_id,
            process_id=process_id,
            file_name=name,
            fingerprint=hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest(),
            parts=len(parts),
            first_at=parts[0].at,
            last_at=parts[-1].at,
            columns=columns,
            data=body,
            loaded_by=actor.user_id,
        )
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=p.plant_id,
            action="studio.parts_loaded",
            entity_type="studio_process",
            entity_id=process_id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"file_name": name, "parts": len(parts)},
            ip=ip,
        )
    return PastParts(name, len(parts), parts[0].at, parts[-1].at, columns)


@dataclass(frozen=True, slots=True)
class _Pair:
    plant: tenancy.PlantInfo
    line: str
    code: str
    old: StudioVersion
    new: StudioVersion
    labels: tuple[str, str]
    past: PastParts | None
    parts: list[Part]
    result: Comparison


async def _pair(
    sessions: Sessions, actor: Actor, process_id: uuid.UUID, before: uuid.UUID, after: uuid.UUID
) -> _Pair:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        p = await repository.process(s, actor.plant_ids, process_id)
        if p is None:
            raise NOT_FOUND
        found = {v.id: v for v in await repository.versions(s, process_id)}
        past = await repository.part_set(s, process_id, data=True)
        (plant,) = await tenancy.plants(s, [p.plant_id])
        old, new = found.get(before), found.get(after)
        if old is None or new is None:
            raise NOT_FOUND
        parts = _parts(past) if past else []
        info = _past(past)
    # Two files can carry the same number (before and after an upgrade).
    labels = (f"Version {old.number}", f"Version {new.number}")
    if old.number == new.number:
        labels = ("Before", "After")
    names = (
        ("the version before", "the version after")
        if old.number == new.number
        else (f"version {old.number}", f"version {new.number}")
    )
    result = await anyio.to_thread.run_sync(
        compare, Station.from_dict(old.graph), Station.from_dict(new.graph), parts, names
    )
    return _Pair(plant, p.line, p.station, old, new, labels, info, parts, result)


def _parts(p: StudioPartSet) -> list[Part]:
    d = p.data
    values = d["values"]
    return [
        Part(serial, datetime.fromisoformat(at), {c: col[i] for c, col in values.items()})
        for i, (serial, at) in enumerate(zip(d["serial"], d["at"], strict=True))
    ]


def _side(v: StudioVersion, label: str, run: Run | None, parts: list[Part]) -> Side:
    def at(i: int) -> Moment:
        return Moment(parts[i].serial, parts[i].at)

    if run is None:
        return Side(_version(v), label, None, None, [], 0)
    stopped = at(run.stopped) if run.stopped is not None else None
    holds = [i for i in run.holds if i != run.stopped]
    return Side(
        _version(v), label, len(run.results), stopped, [at(i) for i in holds[:MAX_MARKS]],
        len(holds),
    )  # fmt: skip


def _change(c: Change, pair: _Pair) -> ChangeView:
    step_after = c.step_id or ""
    step_before = c.old_id or step_after
    new = Station.from_dict(pair.new.graph)
    shown = []
    if c.parts:
        # Both limits on the recorded reading, as the check itself decided them.
        value = next(s for s in new.steps if s.id == step_after).settings.get("value", "")
        free = pair.result.free
        assert free is not None
        for i in c.parts[:SHOWN]:
            p = pair.parts[i]
            was, now = free[0].results[i].checks, free[1].results[i].checks
            shown.append(
                ChangedPart(
                    p.serial, p.at, {words.label(value): p.values.get(value)},
                    was.get(step_before), now.get(step_after),
                )
            )  # fmt: skip
    return ChangeView(
        c.kind, c.title, c.before, c.after,
        c.step_id if c.side == "after" else step_before or None, c.side, c.effect, c.tone, shown,
        len(c.parts),
    )  # fmt: skip


async def compare_versions(
    sessions: Sessions, actor: Actor, process_id: uuid.UUID, before: uuid.UUID, after: uuid.UUID
) -> CompareView:
    """Two versions of one station: what changed, and what it does to its past parts."""
    x = await _pair(sessions, actor, process_id, before, after)
    r = x.result
    return CompareView(
        process_id=process_id,
        plant_code=x.plant.code,
        line=x.line,
        code=x.code,
        name=x.new.name,
        time_zone=x.plant.time_zone,
        before=_side(x.old, x.labels[0], r.before, x.parts),
        after=_side(x.new, x.labels[1], r.after, x.parts),
        verdict=r.verdict,
        title=r.title,
        why=r.why,
        fix=r.fix,
        to_check=r.to_check,
        changes=[_change(c, x) for c in r.changes],
        past_parts=x.past,
    )


def _ended(r: Result | None) -> str:
    return "not made" if r is None else "pass" if r.passed else "fail"


def _safe(cell: object) -> object:
    """A cell a spreadsheet would run as a formula is kept as text."""
    return f"'{cell}" if isinstance(cell, str) and cell[:1] in ("=", "+", "-", "@", "\t") else cell


async def compare_download(
    sessions: Sessions,
    actor: Actor,
    process_id: uuid.UUID,
    before: uuid.UUID,
    after: uuid.UUID,
    *,
    ip: str | None,
) -> str:
    """Every past part with how it ends in both versions, as CSV."""
    x = await _pair(sessions, actor, process_id, before, after)
    if x.result.before is None or x.result.after is None:
        raise AppError(422, "no_past_parts", "Load past parts first, then download the result.")
    zone = ZoneInfo(x.plant.time_zone)
    columns = x.past.values if x.past else []
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["serial", "time", *columns, *x.labels, "same"])
    a, b = x.result.before.results, x.result.after.results
    for i, p in enumerate(x.parts):
        was, now = (r[i] if i < len(r) else None for r in (a, b))
        same = (
            was is not None and now is not None and (was.passed, was.told) == (now.passed, now.told)
        )
        w.writerow(
            [
                _safe(p.serial), p.at.astimezone(zone).isoformat(timespec="seconds"),
                *(_safe(p.values.get(c)) for c in columns), _ended(was), _ended(now),
                "yes" if same else "no",
            ]
        )  # fmt: skip
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=x.new.plant_id,
            action="studio.compare_downloaded",
            entity_type="studio_process",
            entity_id=process_id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"before": str(before), "after": str(after), "parts": len(x.parts)},
            ip=ip,
        )
    return out.getvalue()


async def welcomed(sessions: Sessions, actor: Actor) -> bool:
    """Whether this person has already seen Studio's welcome."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        return await repository.welcomed(s, actor.user_id)


async def set_welcomed(sessions: Sessions, actor: Actor) -> None:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        await repository.set_welcomed(s, actor.tenant_id, actor.user_id)
