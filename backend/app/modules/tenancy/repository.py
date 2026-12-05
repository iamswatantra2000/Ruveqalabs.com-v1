"""SQL for the tenancy module's own tables (tenant-scoped)."""

import uuid

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def tenant_for_slug(session: AsyncSession, slug: str) -> uuid.UUID | None:
    """Pre-sign-in: workspace address (acme.ruveqalabs.com -> 'acme') to tenant id, via the
    narrow auth_tenant_by_slug() function. Needed for employee-ID sign-in."""
    result = await session.execute(text("SELECT auth_tenant_by_slug(:slug)"), {"slug": slug})
    tenant_id: uuid.UUID | None = result.scalar_one()
    return tenant_id
