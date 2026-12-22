"""Request tenant context: sets SET LOCAL app.tenant_id / app.plant_ids per transaction."""

import uuid
from collections.abc import Sequence
from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


@dataclass(frozen=True, slots=True)
class TenantContext:
    """Who a request acts for. plant_ids = the user's memberships, or a tablet's plant."""

    tenant_id: uuid.UUID
    plant_ids: tuple[uuid.UUID, ...]

    @classmethod
    def of(cls, tenant_id: uuid.UUID, plant_ids: Sequence[uuid.UUID] = ()) -> "TenantContext":
        return cls(tenant_id, tuple(plant_ids))


# jit off: Postgres over-guesses the rows of our plant queries and compiles them, which took longer
# than running them (22 Dec 2026: the trace 7.9 s with it, 3.2 s without). Same answers either way.
_SET_CONTEXT = text(
    "SELECT set_config('app.tenant_id', :tenant_id, true),"
    "       set_config('app.plant_ids', :plant_ids, true),"
    "       set_config('jit', 'off', true)"
)


async def apply_tenant_context(session: AsyncSession, ctx: TenantContext) -> None:
    """Bind the open transaction to a tenant. `true` = SET LOCAL: cleared at commit/rollback."""
    await session.execute(
        _SET_CONTEXT,
        {
            "tenant_id": str(ctx.tenant_id),
            "plant_ids": "{" + ",".join(str(p) for p in ctx.plant_ids) + "}",
        },
    )
