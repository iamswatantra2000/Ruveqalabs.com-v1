"""SQL for the identity module's own tables (tenant-scoped)."""

import uuid
from datetime import datetime

from sqlalchemy import func, select, text, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.models import User


async def tenant_for_email(session: AsyncSession, email: str) -> uuid.UUID | None:
    """Pre-sign-in: which tenant owns this email? Uses the narrow auth_tenant_by_email()
    function, because before sign-in RLS hides every user row. Returns only the tenant id."""
    result = await session.execute(text("SELECT auth_tenant_by_email(:email)"), {"email": email})
    tenant_id: uuid.UUID | None = result.scalar_one()
    return tenant_id


async def find_by_identifier(session: AsyncSession, identifier: str) -> User | None:
    """In the current tenant context: by email (contains @) or by employee ID."""
    ident = identifier.strip()
    where = User.email == ident.lower() if "@" in ident else User.employee_id == ident
    # FOR UPDATE: concurrent wrong attempts must not lose a failed_attempts increment.
    return (await session.execute(select(User).where(where).with_for_update())).scalar_one_or_none()


async def get(session: AsyncSession, user_id: uuid.UUID) -> User | None:
    return await session.get(User, user_id)


async def set_attempts(
    session: AsyncSession, user_id: uuid.UUID, attempts: int, locked_until: datetime | None
) -> None:
    await session.execute(
        update(User)
        .where(User.id == user_id)
        .values(failed_attempts=attempts, locked_until=locked_until, updated_at=text("now()"))
    )


async def set_password_hash(session: AsyncSession, user_id: uuid.UUID, password_hash: str) -> None:
    await session.execute(
        update(User).where(User.id == user_id).values(password_hash=password_hash)
    )


async def labels(session: AsyncSession, user_ids: list[uuid.UUID]) -> dict[uuid.UUID, str]:
    """Employee ID where there is one, else display name (what the floor and audit show)."""
    rows = await session.execute(
        select(User.id, func.coalesce(User.employee_id, User.display_name)).where(
            User.id.in_(user_ids)
        )
    )
    return {r[0]: r[1] for r in rows}
