"""Public interface of the ncr module; the only thing other modules may import.

Slice 0 stub: raise an NCR (number allocated per plant and year, status draft) and read them.
The state machine (Draft -> Investigating -> ... -> Closed) arrives with Flow B.
"""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.modules.audit import service as audit
from app.modules.identity.service import Actor, context_of
from app.modules.ncr import repository
from app.modules.ncr.models import Ncr
from app.modules.tenancy import service as tenancy

NOT_FOUND = AppError(404, "ncr_not_found", "That NCR doesn't exist or isn't in your plants.")


@dataclass(frozen=True, slots=True)
class NcrInfo:
    id: uuid.UUID
    number: str
    title: str
    status: str
    plant_id: uuid.UUID
    plant_code: str
    created_by: uuid.UUID
    created_at: datetime


def _info(ncr: Ncr, codes: dict[uuid.UUID, str]) -> NcrInfo:
    return NcrInfo(
        ncr.id,
        ncr.number,
        ncr.title,
        ncr.status,
        ncr.plant_id,
        codes[ncr.plant_id],
        ncr.created_by,
        ncr.created_at,
    )


def number_prefix(plant_code: str, year: int) -> str:
    return f"NCR-{plant_code}-{year}-"


async def raise_ncr(
    sessions: Sessions, actor: Actor, *, plant_id: uuid.UUID, title: str, ip: str | None
) -> NcrInfo:
    """Create a draft NCR. `actor` must come from require(Action.RAISE_NCR)."""
    actor.check_plant(plant_id)
    year = datetime.now(UTC).year  # UTC year; plant time zones arrive with plant settings
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        (plant,) = await tenancy.plants(s, [plant_id])
        prefix = number_prefix(plant.code, year)
        await repository.lock_number_series(s, f"ncr:{actor.tenant_id}:{plant_id}:{year}")
        seq = await repository.last_sequence(s, prefix) + 1
        ncr = await repository.insert(
            s,
            Ncr(
                tenant_id=actor.tenant_id,
                plant_id=plant_id,
                number=f"{prefix}{seq:03d}",
                title=title,
                created_by=actor.user_id,
            ),
        )
        await audit.record(
            s,
            tenant_id=actor.tenant_id,
            plant_id=plant_id,
            action="ncr.created",
            entity_type="ncr",
            entity_id=ncr.id,
            actor_type="user",
            actor_id=actor.user_id,
            data={"number": ncr.number, "title": ncr.title, "status": ncr.status},
            ip=ip,
        )
    return _info(ncr, {plant.id: plant.code})


async def list_ncrs(sessions: Sessions, actor: Actor, *, limit: int) -> list[NcrInfo]:
    """Newest first, in the plants where `actor` may view NCRs (require_any(*VIEW_NCRS))."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncrs = await repository.newest(s, list(actor.plant_ids), limit)
        codes = {p.id: p.code for p in await tenancy.plants(s, list(actor.plant_ids))}
    return [_info(n, codes) for n in ncrs]


async def get_ncr(sessions: Sessions, actor: Actor, ncr_id: uuid.UUID) -> NcrInfo:
    """404, never 403, for an NCR outside the actor's plants: don't confirm it exists."""
    async with tenant_transaction(sessions, context_of(actor.session)) as s:
        ncr = await repository.get(s, ncr_id)  # RLS already hides other tenants and plants
        if ncr is None or ncr.plant_id not in actor.plant_ids:
            raise NOT_FOUND
        (plant,) = await tenancy.plants(s, [ncr.plant_id])
    return _info(ncr, {plant.id: plant.code})
