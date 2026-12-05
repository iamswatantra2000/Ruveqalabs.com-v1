"""SQL for the identity module's own tables (tenant-scoped)."""

import uuid

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def tenant_for_email(session: AsyncSession, email: str) -> uuid.UUID | None:
    """Pre-sign-in: which tenant owns this email? Uses the narrow auth_tenant_by_email()
    function, because before sign-in RLS hides every user row. Returns only the tenant id."""
    result = await session.execute(text("SELECT auth_tenant_by_email(:email)"), {"email": email})
    tenant_id: uuid.UUID | None = result.scalar_one()
    return tenant_id
