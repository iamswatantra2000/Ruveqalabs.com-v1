"""Public interface of the audit module; the only thing other modules may import."""

import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal

from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import request_id_var
from app.modules.audit import repository
from app.modules.audit.models import AuditEvent

ActorType = Literal["user", "ai", "system"]


async def record(
    session: AsyncSession,
    *,
    tenant_id: uuid.UUID,
    action: str,
    entity_type: str,
    actor_type: ActorType,
    actor_id: uuid.UUID | None = None,
    entity_id: uuid.UUID | None = None,
    plant_id: uuid.UUID | None = None,
    data: dict[str, Any] | None = None,
    ip: str | None = None,
) -> None:
    """Append one audit event in the caller's (tenant-scoped) transaction: it commits or rolls
    back together with the change it describes. occurred_at is the database clock at insert
    (not transaction start), so events written in one transaction keep their order."""
    session.add(
        AuditEvent(
            tenant_id=tenant_id,
            plant_id=plant_id,
            actor_type=actor_type,
            actor_id=actor_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            data=data or {},
            ip=ip,
            request_id=request_id_var.get(),
            occurred_at=func.clock_timestamp(),
        )
    )
    await session.flush()


@dataclass(frozen=True, slots=True)
class EventInfo:
    at: datetime
    actor_id: uuid.UUID | None
    action: str
    data: dict[str, Any]


async def for_entity(
    session: AsyncSession, entity_type: str, entity_id: uuid.UUID, *, limit: int = 200
) -> list[EventInfo]:
    """The history of one record, newest first, without IP or request ids. The caller has
    already checked that the person may see the record."""
    rows = await repository.for_entity(session, entity_type, entity_id, limit)
    return [EventInfo(e.occurred_at, e.actor_id, e.action, e.data) for e in rows]
