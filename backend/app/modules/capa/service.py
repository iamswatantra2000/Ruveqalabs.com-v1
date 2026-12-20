"""Public interface of the capa module; the only thing other modules may import.

D-001: CAPA is a task list with owners and due dates; the quality head closes the NCR when every
action is done. Callers (ncr.service) own the transaction and the permission check.
"""

import uuid
from dataclasses import dataclass
from datetime import UTC, date, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.modules.capa import repository
from app.modules.capa.models import CapaAction

NOT_FOUND = AppError(404, "action_not_found", "That action doesn't exist or isn't in your plants.")
KINDS = ("corrective", "preventive")


@dataclass(frozen=True, slots=True)
class ActionInfo:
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


def _info(a: CapaAction) -> ActionInfo:
    return ActionInfo(
        a.id,
        a.ncr_id,
        a.kind,
        a.title,
        a.owner,
        a.owner_email,
        a.due_on,
        a.check,
        a.status,
        a.evidence,
        a.done_by,
        a.done_at,
    )


async def for_ncr(s: AsyncSession, ncr_id: uuid.UUID) -> list[ActionInfo]:
    return [_info(a) for a in await repository.for_ncr(s, ncr_id)]


async def for_ncrs(s: AsyncSession, ncr_ids: list[uuid.UUID]) -> list[ActionInfo]:
    return [_info(a) for a in await repository.for_ncrs(s, ncr_ids)]


async def owners(s: AsyncSession, plant_id: uuid.UUID) -> set[str]:
    return await repository.owners(s, plant_id)


async def late(s: AsyncSession, plant_id: uuid.UUID, today: date) -> list[ActionInfo]:
    """Open actions due before `today`, the plant's own date."""
    return [_info(a) for a in await repository.late(s, plant_id, today)]


async def set_email(
    s: AsyncSession, action_id: uuid.UUID, *, ncr_id: uuid.UUID, email: str | None
) -> ActionInfo:
    a = await repository.get(s, action_id, lock=True)
    if a is None or a.ncr_id != ncr_id:
        raise NOT_FOUND
    if a.status == "done":
        raise AppError(409, "action_done", "That action is already done.")
    a.owner_email = email
    return _info(a)


async def add(
    s: AsyncSession,
    *,
    tenant_id: uuid.UUID,
    plant_id: uuid.UUID,
    ncr_id: uuid.UUID,
    kind: str,
    title: str,
    owner: str,
    due_on: date,
    check: str | None = None,
    owner_email: str | None = None,
    created_by: uuid.UUID,
) -> ActionInfo:
    if kind not in KINDS:
        raise AppError(422, "bad_kind", "An action is corrective or preventive.")
    a = await repository.insert(
        s,
        CapaAction(
            tenant_id=tenant_id,
            plant_id=plant_id,
            ncr_id=ncr_id,
            position=await repository.next_position(s, ncr_id),
            kind=kind,
            title=title,
            owner=owner,
            owner_email=owner_email,
            due_on=due_on,
            check=check,
            created_by=created_by,
        ),
    )
    return _info(a)


async def mark_done(
    s: AsyncSession,
    action_id: uuid.UUID,
    *,
    plant_ids: tuple[uuid.UUID, ...],
    by: uuid.UUID,
    evidence: str,
) -> ActionInfo:
    a = await repository.get(s, action_id, lock=True)
    if a is None or a.plant_id not in plant_ids:
        raise NOT_FOUND
    if a.status == "done":
        raise AppError(409, "action_done", "That action is already done.")
    a.status, a.evidence, a.done_by, a.done_at = "done", evidence, by, datetime.now(UTC)
    return _info(a)


async def remove(
    s: AsyncSession, action_id: uuid.UUID, *, ncr_id: uuid.UUID, plant_ids: tuple[uuid.UUID, ...]
) -> None:
    """Delete an open action (only while the 8D is being written; the caller checks that)."""
    a = await repository.get(s, action_id, lock=True)
    if a is None or a.ncr_id != ncr_id or a.plant_id not in plant_ids:
        raise NOT_FOUND
    if a.status == "done":
        raise AppError(409, "action_done", "A done action stays on the record.")
    await repository.delete(s, a)
