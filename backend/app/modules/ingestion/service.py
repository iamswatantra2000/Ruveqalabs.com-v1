"""Public interface of the ingestion module; the only thing other modules may import.

Flow (Slice 1): upload -> the file goes to object storage and is checked at once (detect
template, validate every row) -> report -> load (re-read the stored file, check again, COPY
into the MES tables in one transaction) -> rollback (delete every row of that job).

Statuses: needs_answer (the file doesn't say how its dates or numbers are written; see
formats.py) | has_errors (report only) | ready (0 errors, can load) | loaded | rolled_back
(was loaded) | discarded (never loaded; frees the file for a new upload).
"""

import hashlib
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import PurePath
from typing import Any
from zoneinfo import ZoneInfo

import anyio
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.core.storage import ObjectStore
from app.modules.audit import service as audit
from app.modules.identity.service import Actor, context_of
from app.modules.ingestion import repository
from app.modules.ingestion.models import ImportJob
from app.modules.ingestion.reader import FileBlocked, read_workbook
from app.modules.ingestion.template import Rules
from app.modules.ingestion.validate import Report, UnknownLayout, check
from app.modules.masterdata import service as masterdata
from app.modules.mesdata import service as mesdata
from app.modules.tenancy import service as tenancy

MAX_STORED_ISSUES = 2000
OPEN = ("needs_answer", "has_errors", "ready")  # checked, not loaded yet
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

NOT_FOUND = AppError(404, "import_not_found", "That import doesn't exist or isn't in your plants.")
UNKNOWN_LAYOUT = AppError(
    422,
    "unknown_layout",
    "We don't recognise this export's sheets. It needs a mapping template first; send us one "
    "sample file and we'll add it.",
)


@dataclass(frozen=True, slots=True)
class ImportInfo:
    id: uuid.UUID
    number: str
    status: str
    plant_id: uuid.UUID
    plant_code: str
    file_name: str
    file_size: int
    template: str
    sheets: list[dict[str, Any]]
    summary: dict[str, Any]
    loaded_counts: dict[str, int] | None
    created_by: uuid.UUID
    created_at: datetime
    loaded_at: datetime | None
    rolled_back_at: datetime | None
    questions: list[dict[str, Any]]
    read_as: dict[str, str]
    time_zone: str
    issues: list[dict[str, Any]] | None = None  # only on get_import


@dataclass(frozen=True, slots=True)
class PlantHealth:
    plant_id: uuid.UUID
    plant_code: str
    plant_name: str
    parts: int
    first_at: datetime | None
    last_at: datetime | None
    stations: list[str]
    rows: dict[str, int]
    last_import: ImportInfo | None
    time_zone: str


def _info(
    job: ImportJob, plants: dict[uuid.UUID, tenancy.PlantInfo], *, with_issues: bool = False
) -> ImportInfo:
    return ImportInfo(
        job.id, job.number, job.status, job.plant_id, plants[job.plant_id].code, job.file_name,
        job.file_size, job.template, job.sheets, job.summary, job.loaded_counts, job.created_by,
        job.created_at, job.loaded_at, job.rolled_back_at, job.questions, job.read_as,
        plants[job.plant_id].time_zone, job.issues if with_issues else None,
    )  # fmt: skip


def _parse(
    data: bytes, now: datetime, time_zone: str, rules: Rules, read_as: dict[str, str]
) -> Report:
    sheets, notes = read_workbook(data)
    return check(sheets, notes, now=now, time_zone=time_zone, rules=rules, read_as=read_as)


async def _rules(s: AsyncSession, plant: tenancy.PlantInfo) -> Rules:
    codes = await masterdata.defects(s, plant.id)
    return Rules(plant.serial_example, codes.names, codes.words)


async def _report(data: bytes, time_zone: str, rules: Rules, read_as: dict[str, str]) -> Report:
    try:
        return await anyio.to_thread.run_sync(
            _parse, data, datetime.now(UTC), time_zone, rules, read_as
        )
    except FileBlocked as exc:
        raise AppError(422, exc.code, exc.message) from exc
    except UnknownLayout as exc:
        raise UNKNOWN_LAYOUT from exc


def _when(at: datetime, time_zone: str) -> str:
    return f"{at.astimezone(ZoneInfo(time_zone)):%d %b %Y}".lstrip("0")


async def upload(
    sessions: Sessions,
    store: ObjectStore,
    actor: Actor,
    *,
    plant_id: uuid.UUID,
    file_name: str,
    data: bytes,
    ip: str | None,
) -> ImportInfo:
    """Store the file and check it. `actor` must come from require(Action.IMPORT_DATA)."""
    actor.check_plant(plant_id)
    sha = hashlib.sha256(data).hexdigest()
    ctx = context_of(actor.session)
    async with tenant_transaction(sessions, ctx) as s:
        prior = await repository.active_with_sha(s, sha)
        (plant,) = await tenancy.plants(s, [plant_id])
        rules = await _rules(s, plant)
    if prior is not None:
        verb = "imported" if prior.status == "loaded" else "uploaded"
        raise AppError(
            409,
            "duplicate_file",
            f"This file was already {verb} as {prior.number} on "
            f"{_when(prior.created_at, plant.time_zone)}. "
            "Roll that import back first, or upload a new export.",
            {"number": prior.number, "import_id": str(prior.id)},
        )

    report = await _report(data, plant.time_zone, rules, {})
    summary = report.summary()
    job_id = uuid.uuid4()
    name = PurePath(file_name).name[:200] or "upload.xlsx"
    key = f"{actor.tenant_id}/{plant_id}/imports/{job_id}/{sha}{PurePath(name).suffix.lower()}"
    await store.put(key, data, XLSX)

    async with tenant_transaction(sessions, ctx) as s:
        (plant,) = await tenancy.plants(s, [plant_id])
        job = await repository.insert(
            s,
            ImportJob(
                id=job_id,
                tenant_id=actor.tenant_id,
                plant_id=plant_id,
                number=await repository.next_number(s, actor.tenant_id),
                status=report.status,
                file_name=name,
                file_size=len(data),
                file_sha256=sha,
                storage_key=key,
                template=report.template,
                sheets=report.sheets,
                summary=summary,
                issues=[i.to_dict() for i in report.issues[:MAX_STORED_ISSUES]],
                questions=report.questions,
                read_as={},
                created_by=actor.user_id,
            ),
        )
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=plant_id,
            action="import.uploaded",
            entity_type="import_job",
            entity_id=job.id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"number": job.number, "file": name, "sha256": sha, **_counts(summary)},
            ip=ip,
        )
    return _info(job, {plant.id: plant})


def _counts(summary: dict[str, Any]) -> dict[str, int]:
    return {k: summary[k] for k in ("rows_checked", "ready", "warnings", "errors")}


async def list_imports(sessions: Sessions, actor: Actor, *, limit: int) -> list[ImportInfo]:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        jobs = await repository.newest(s, list(actor.plant_ids), limit)
        by_id = {p.id: p for p in await tenancy.plants(s, list(actor.plant_ids))}
    return [_info(j, by_id) for j in jobs]


async def get_import(sessions: Sessions, actor: Actor, job_id: uuid.UUID) -> ImportInfo:
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        job = await _visible(s, actor, job_id)
        (plant,) = await tenancy.plants(s, [job.plant_id])
    return _info(job, {plant.id: plant}, with_issues=True)


async def _visible(s: Any, actor: Actor, job_id: uuid.UUID, *, lock: bool = False) -> ImportJob:
    job = await repository.get(s, job_id, lock=lock)  # RLS hides other tenants and plants
    if job is None or job.plant_id not in actor.plant_ids:
        raise NOT_FOUND
    return job


async def set_format(
    sessions: Sessions,
    store: ObjectStore,
    actor: Actor,
    job_id: uuid.UUID,
    *,
    answers: dict[str, str],
    ip: str | None,
) -> ImportInfo:
    """Answer the import's questions (or change an answer before loading) and check the stored
    file again. Only what was asked can be answered: the file's own evidence always wins."""
    ctx = context_of(actor.session)
    async with tenant_transaction(sessions, ctx) as s:
        job = await _visible(s, actor, job_id)
        _require_open(job)
        asked = {q["key"] for q in job.questions}
        if not answers or not answers.keys() <= asked:
            raise AppError(422, "not_asked", "This file already says how it writes these.")
        key, before = job.storage_key, dict(job.read_as)
        (plant,) = await tenancy.plants(s, [job.plant_id])
        rules = await _rules(s, plant)
    read_as = before | answers
    report = await _report(await store.get(key), plant.time_zone, rules, read_as)

    async with tenant_transaction(sessions, ctx) as s:
        job = await _visible(s, actor, job_id, lock=True)
        _require_open(job)
        if job.read_as != before:
            raise AppError(409, "import_changed", "Someone else just answered this. Try again.")
        job.read_as, job.questions, job.status = read_as, report.questions, report.status
        job.sheets, job.summary = report.sheets, report.summary()
        job.issues = [i.to_dict() for i in report.issues[:MAX_STORED_ISSUES]]
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=job.plant_id,
            action="import.format_set",
            entity_type="import_job",
            entity_id=job.id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"number": job.number, "read_as": read_as, "before": before},
            ip=ip,
        )
        (plant,) = await tenancy.plants(s, [job.plant_id])
    return _info(job, {plant.id: plant}, with_issues=True)


def _require_open(job: ImportJob) -> None:
    if job.status not in OPEN:
        raise AppError(409, "import_closed", f"{job.number} is already {_label(job.status)}.")


async def load(
    sessions: Sessions, store: ObjectStore, actor: Actor, job_id: uuid.UUID, *, ip: str | None
) -> ImportInfo:
    """Load a ready import into the MES tables: all rows or none."""
    ctx = context_of(actor.session)
    async with tenant_transaction(sessions, ctx) as s:
        job = await _visible(s, actor, job_id)
        _require_status(job, "ready")
        key, read_as = job.storage_key, dict(job.read_as)
        (plant,) = await tenancy.plants(s, [job.plant_id])
        rules = await _rules(s, plant)
    report = await _report(await store.get(key), plant.time_zone, rules, read_as)
    if report.status != "ready":  # the template or rules changed since upload
        raise AppError(409, "import_has_errors", "This file has errors now. Upload it again.")

    async with tenant_transaction(sessions, ctx) as s:
        job = await _visible(s, actor, job_id, lock=True)
        _require_status(job, "ready")  # a second click while the first load ran
        if job.read_as != read_as:  # the answer was changed while this load was reading the file
            raise AppError(409, "import_changed", "The file's format was changed. Try again.")
        now = await tenancy.lock_plant(s, job.plant_id)  # no setting changes until this commits
        if (now.time_zone, await _rules(s, now)) != (plant.time_zone, rules):
            raise AppError(409, "import_changed", "The plant's settings were changed. Try again.")
        counts = await mesdata.load_rows(
            s,
            tenant_id=actor.tenant_id,
            plant_id=job.plant_id,
            import_job_id=job.id,
            records=report.records,
        )
        job.status, job.loaded_counts, job.loaded_at = "loaded", counts, datetime.now(UTC)
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=job.plant_id,
            action="import.loaded",
            entity_type="import_job",
            entity_id=job.id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"number": job.number, "rows": counts},
            ip=ip,
        )
        (plant,) = await tenancy.plants(s, [job.plant_id])
    return _info(job, {plant.id: plant})


async def rollback(
    sessions: Sessions, actor: Actor, job_id: uuid.UUID, *, ip: str | None
) -> ImportInfo:
    """Loaded -> remove every row it loaded (rolled_back). Not loaded -> discard the report."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        job = await _visible(s, actor, job_id, lock=True)
        if job.status == "loaded":
            removed = await mesdata.delete_job(s, job.id)
            job.status, action = "rolled_back", "import.rolled_back"
        elif job.status in OPEN:
            removed, job.status, action = {}, "discarded", "import.discarded"
        else:
            raise AppError(409, "import_closed", f"{job.number} is already {_label(job.status)}.")
        job.rolled_back_at = datetime.now(UTC)
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=job.plant_id,
            action=action,
            entity_type="import_job",
            entity_id=job.id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"number": job.number, "rows_removed": removed},
            ip=ip,
        )
        (plant,) = await tenancy.plants(s, [job.plant_id])
    return _info(job, {plant.id: plant})


def _label(status: str) -> str:
    return status.replace("_", " ")


def _require_status(job: ImportJob, status: str) -> None:
    if job.status == status:
        return
    if job.status == "needs_answer":
        raise AppError(
            409, "import_needs_answer", "Say how this file writes its dates and numbers first."
        )
    if job.status == "has_errors":
        raise AppError(409, "import_has_errors", "Fix the errors in your file and upload it again.")
    raise AppError(
        409, "import_not_ready", f"{job.number} is {_label(job.status)}, so it can't load."
    )


async def health(sessions: Sessions, actor: Actor) -> list[PlantHealth]:
    """The data-health card: what MES data each plant has and the import it came from."""
    plant_ids = list(actor.plant_ids)
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        plants = await tenancy.plants(s, plant_ids)
        cov = {c.plant_id: c for c in await mesdata.coverage(s, plant_ids)}
        last = await repository.last_loaded(s, plant_ids)
        rows = {p.id: await mesdata.table_counts(s, [p.id]) for p in plants}
    by_id = {p.id: p for p in plants}
    return [
        PlantHealth(
            p.id,
            p.code,
            p.name,
            cov[p.id].parts,
            cov[p.id].first_at,
            cov[p.id].last_at,
            cov[p.id].stations,
            rows[p.id],
            _info(last[p.id], by_id) if p.id in last else None,
            p.time_zone,
        )  # fmt: skip
        for p in plants
    ]
