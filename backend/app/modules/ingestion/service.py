"""Public interface of the ingestion module; the only thing other modules may import.

Flow: upload -> the file goes to object storage -> its columns are known (the built-in template,
or a layout the plant saved) or a person matches them once -> every row is checked -> report ->
load (re-read the stored file, check again, COPY into the MES tables in one transaction) ->
rollback (delete every row of that job).

Statuses: needs_match (nobody has said what the columns hold; see layouts.py) | needs_answer (the
file doesn't say how its dates or numbers are written; see formats.py) | has_errors (report only) |
ready (0 errors, can load) | loaded | rolled_back (was loaded) | discarded (never loaded; frees the
file for a new upload).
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
from app.modules.drift import service as drift
from app.modules.identity.service import Actor, context_of
from app.modules.ingestion import layouts, repository
from app.modules.ingestion.issues import Issue
from app.modules.ingestion.matched import check_matched
from app.modules.ingestion.models import ImportJob, ImportLayout
from app.modules.ingestion.reader import FileBlocked, read_workbook
from app.modules.ingestion.template import Rules
from app.modules.ingestion.validate import Report, UnknownLayout, check
from app.modules.masterdata import service as masterdata
from app.modules.mesdata import service as mesdata
from app.modules.tenancy import service as tenancy

MAX_STORED_ISSUES = 2000
OPEN = ("needs_match", "needs_answer", "has_errors", "ready")  # checked, not loaded yet
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

NOT_FOUND = AppError(404, "import_not_found", "That import doesn't exist or isn't in your plants.")
CHANGED = AppError(409, "import_changed", "Someone else just answered this. Try again.")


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
    issues: list[dict[str, Any]] | None = None  # only on get_import, like `match`
    match: dict[str, Any] | None = None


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
    lots: int


def _info(
    job: ImportJob, plants: dict[uuid.UUID, tenancy.PlantInfo], *, with_issues: bool = False
) -> ImportInfo:
    return ImportInfo(
        job.id, job.number, job.status, job.plant_id, plants[job.plant_id].code, job.file_name,
        job.file_size, job.template, job.sheets, job.summary, job.loaded_counts, job.created_by,
        job.created_at, job.loaded_at, job.rolled_back_at, job.questions, job.read_as,
        plants[job.plant_id].time_zone, job.issues if with_issues else None,
        job.match if with_issues else None,
    )  # fmt: skip


def _parse(
    data: bytes,
    name: str,
    now: datetime,
    time_zone: str,
    rules: Rules,
    read_as: dict[str, str],
    match: dict[str, Any] | None,
    saved: list[dict[str, Any]],
) -> tuple[Report, dict[str, Any] | None]:
    """The file's check, and what its columns hold (None for the built-in template)."""
    sheets, notes = read_workbook(data, name)
    if match is None:
        try:
            return check(
                sheets, notes, now=now, time_zone=time_zone, rules=rules, read_as=read_as
            ), None
        except UnknownLayout:
            match = layouts.propose(sheets, saved)
    if not match["answered"]:
        known = [
            {"name": s.name, "label": s.name, "rows": len(s.rows), "tables": [],
             "header_row": s.header_row}
            for s in sheets if s.rows
        ]  # fmt: skip
        return Report(match["layout_name"] or "", known, [], {}, unmatched=True), match
    report = check_matched(
        sheets, notes, match, now=now, time_zone=time_zone, rules=rules, read_as=read_as
    )
    return report, {
        **match,
        "preview": report.preview,
        "parts": report.parts,
        "lots": len(report.lots),
        "pieces": sum(report.lots.values()),
        "changes": report.changes,
    }


async def _rules(s: AsyncSession, plant: tenancy.PlantInfo) -> Rules:
    codes = await masterdata.defects(s, plant.id)
    return Rules(plant.serial_example, codes.names, codes.words)


async def _report(
    data: bytes,
    file_name: str,
    time_zone: str,
    rules: Rules,
    read_as: dict[str, str],
    match: dict[str, Any] | None = None,
    saved: list[dict[str, Any]] | None = None,
) -> tuple[Report, dict[str, Any] | None]:
    try:
        return await anyio.to_thread.run_sync(
            _parse, data, PurePath(file_name).stem[:80] or "File", datetime.now(UTC), time_zone,
            rules, read_as, match, saved or [],
        )  # fmt: skip
    except FileBlocked as exc:
        raise AppError(422, exc.code, exc.message) from exc


async def _saved(s: AsyncSession, plant_id: uuid.UUID) -> list[dict[str, Any]]:
    return [
        {"id": str(x.id), "name": x.name, "sheets": x.sheets, "confirmed": bool(x.confirmed_at)}
        for x in await repository.layouts(s, plant_id)
    ]


async def _compare_lots(s: AsyncSession, plant_id: uuid.UUID, report: Report) -> None:
    """The newest export of a lot counts (ADR-014 rule 3), so one that holds only part of a lot
    would lower its pieces: say so before it is loaded."""
    if not report.lots:
        return
    have = await mesdata.lot_pieces(s, plant_id, list(report.lots))
    drops = [(n, have[n], now) for n, now in report.lots.items() if now < have.get(n, 0)]
    for n, was, now in drops[:20]:
        report.issues.append(
            Issue(
                "warning",
                "lot_drops",
                f"Lot {n} has {now:,} pieces here, but {was:,} in your data. This file's number "
                "will count. If the file holds only part of the lot, export the whole lot.",
                value=n,
            )
        )
    if len(drops) > 20:
        report.issues.append(
            Issue("warning", "lot_drops", f"{len(drops) - 20:,} more lots have fewer pieces here.")
        )


def _store(job: ImportJob, report: Report, match: dict[str, Any] | None) -> None:
    """Put a new check on the import."""
    job.match, job.template = match, report.template
    job.questions, job.status = report.questions, report.status
    job.sheets, job.summary = report.sheets, report.summary()
    job.issues = [i.to_dict() for i in report.issues[:MAX_STORED_ISSUES]]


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
        saved = await _saved(s, plant_id)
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

    job_id = uuid.uuid4()
    name = PurePath(file_name).name[:200] or "upload.xlsx"
    report, match = await _report(data, name, plant.time_zone, rules, {}, saved=saved)
    key = f"{actor.tenant_id}/{plant_id}/imports/{job_id}/{sha}{PurePath(name).suffix.lower()}"
    await store.put(key, data, XLSX if data.startswith(b"PK") else "application/octet-stream")

    async with tenant_transaction(sessions, ctx) as s:
        (plant,) = await tenancy.plants(s, [plant_id])
        await _compare_lots(s, plant_id, report)
        summary = report.summary()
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
                match=match,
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
        key, before, match, name = job.storage_key, dict(job.read_as), job.match, job.file_name
        (plant,) = await tenancy.plants(s, [job.plant_id])
        rules = await _rules(s, plant)
    read_as = before | answers
    report, checked = await _report(
        await store.get(key), name, plant.time_zone, rules, read_as, match
    )

    async with tenant_transaction(sessions, ctx) as s:
        job = await _visible(s, actor, job_id, lock=True)
        _require_open(job)
        if (job.read_as, job.match) != (before, match):
            raise CHANGED
        job.read_as = read_as
        await _compare_lots(s, job.plant_id, report)
        _store(job, report, checked)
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


async def set_columns(
    sessions: Sessions,
    store: ObjectStore,
    actor: Actor,
    job_id: uuid.UUID,
    *,
    sheets: list[dict[str, Any]],
    ip: str | None,
) -> ImportInfo:
    """Say what the file's columns hold (or change it before loading), check the file, and keep
    the layout for the plant's next file."""
    ctx = context_of(actor.session)
    async with tenant_transaction(sessions, ctx) as s:
        job = await _visible(s, actor, job_id)
        _require_open(job)
        if job.match is None:
            raise AppError(422, "not_asked", "We already know this file's columns.")
        before, key, name, read_as = job.match, job.storage_key, job.file_name, dict(job.read_as)
        (plant,) = await tenancy.plants(s, [job.plant_id])
        rules = await _rules(s, plant)
        taken = {lay.name for lay in await repository.layouts(s, plant.id)}
    match = layouts.answer(before, sheets)
    match["layout_name"] = match["layout_name"] or layouts.suggest_name(match, name, taken)
    report, checked = await _report(
        await store.get(key), name, plant.time_zone, rules, read_as, match
    )
    assert checked is not None

    async with tenant_transaction(sessions, ctx) as s:
        job = await _visible(s, actor, job_id, lock=True)
        _require_open(job)
        if job.match != before or job.read_as != read_as:
            raise CHANGED
        saved = (
            await repository.layout(s, uuid.UUID(checked["layout_id"]))
            if checked["layout_id"]
            else None
        )
        if saved is None:
            saved = await repository.insert_layout(
                s,
                ImportLayout(
                    tenant_id=actor.tenant_id,
                    plant_id=job.plant_id,
                    name=checked["layout_name"],
                    sheets=layouts.to_save(checked, []),
                    created_by=actor.user_id,
                ),
            )
            checked["layout_id"] = str(saved.id)
        else:
            saved.sheets = layouts.to_save(checked, saved.sheets)
            saved.updated_at = datetime.now(UTC)
            saved.confirmed_at = None  # read a row back again: the meaning of a column changed
        checked["confirmed"] = False
        await _compare_lots(s, job.plant_id, report)
        _store(job, report, checked)
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=job.plant_id,
            action="import.columns_matched",
            entity_type="import_job",
            entity_id=job.id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"number": job.number, "layout": saved.name, "sheets": saved.sheets},
            ip=ip,
        )
        (plant,) = await tenancy.plants(s, [job.plant_id])
    return _info(job, {plant.id: plant}, with_issues=True)


async def rename_layout(
    sessions: Sessions, actor: Actor, job_id: uuid.UUID, *, name: str, ip: str | None
) -> ImportInfo:
    """Rename the saved layout this import used."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        job = await _visible(s, actor, job_id, lock=True)
        saved = (
            await repository.layout(s, uuid.UUID(job.match["layout_id"]))
            if job.match and job.match["layout_id"]
            else None
        )
        if saved is None or job.match is None:
            raise AppError(404, "layout_not_found", "This import has no saved layout.")
        old, saved.name = saved.name, name
        job.match, job.template = {**job.match, "layout_name": name}, name
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=job.plant_id,
            action="import.layout_renamed",
            entity_type="import_layout",
            entity_id=saved.id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"from": old, "to": name},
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
        key, read_as, match, name = job.storage_key, dict(job.read_as), job.match, job.file_name
        (plant,) = await tenancy.plants(s, [job.plant_id])
        rules = await _rules(s, plant)
    report, _ = await _report(await store.get(key), name, plant.time_zone, rules, read_as, match)
    if report.status != "ready":  # the template or rules changed since upload
        raise AppError(409, "import_has_errors", "This file has errors now. Upload it again.")

    async with tenant_transaction(sessions, ctx) as s:
        job = await _visible(s, actor, job_id, lock=True)
        _require_status(job, "ready")  # a second click while the first load ran
        if (job.read_as, job.match) != (
            read_as,
            match,
        ):  # the answer was changed while this load was reading the file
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
        if match and (saved := await repository.layout(s, uuid.UUID(match["layout_id"]))):
            saved.confirmed_at = saved.confirmed_at or datetime.now(UTC)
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
        await drift.ask(s, actor.tenant_id, job.plant_id)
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
        if removed:
            await drift.ask(s, actor.tenant_id, job.plant_id)
        (plant,) = await tenancy.plants(s, [job.plant_id])
    return _info(job, {plant.id: plant})


def _label(status: str) -> str:
    return status.replace("_", " ")


def _require_status(job: ImportJob, status: str) -> None:
    if job.status == status:
        return
    if job.status == "needs_match":
        raise AppError(409, "import_needs_match", "Say what this file's columns hold first.")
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
            cov[p.id].lots,
        )  # fmt: skip
        for p in plants
    ]


async def record_sources(
    s: AsyncSession, kind: str, job_ids: list[uuid.UUID]
) -> dict[uuid.UUID, str]:
    """Where a person finds a record's row: the sheet of a workbook ("Serials"), or the file when
    it is a CSV or when several sheets could hold it. `kind`: a key of RECORD_TABLES."""
    out: dict[uuid.UUID, str] = {}
    for job in await repository.by_ids(s, job_ids):
        held = [x for x in job.sheets if RECORD_TABLES[kind] in x["tables"]]
        if job.match is None and kind in ("made", "pass"):
            # The built-in export logs passes with their measurements, and parts in another sheet.
            held = [x for x in held if ("process_parameters" in x["tables"]) == (kind == "pass")]
        one = len(held) == 1 and not job.file_name.lower().endswith(".csv")
        out[job.id] = str(held[0]["name"]) if one else job.file_name
    return out


RECORD_TABLES = {
    "made": "production_events",
    "pass": "production_events",
    "value": "process_parameters",
    "material": "material_consumption",
    "check": "quality_results",
    "change": "equipment_events",
}
