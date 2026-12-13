"""SQL for the identity module's own tables (tenant-scoped)."""

import uuid
from datetime import datetime

from sqlalchemy import func, select, text, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.models import User


async def tenant_for_login_id(session: AsyncSession, login_digest: str) -> uuid.UUID | None:
    """Pre-sign-in: which tenant issued this Employee ID? Uses the narrow
    auth_tenant_by_login_id() function, because before sign-in RLS hides every user row."""
    result = await session.execute(
        text("SELECT auth_tenant_by_login_id(:digest)"), {"digest": login_digest}
    )
    tenant_id: uuid.UUID | None = result.scalar_one()
    return tenant_id


async def find_by_login_id(session: AsyncSession, login_digest: str) -> User | None:
    """In the current tenant context."""
    return (
        await session.execute(select(User).where(User.login_id_hash == login_digest))
    ).scalar_one_or_none()


async def set_login_id(
    session: AsyncSession, user_id: uuid.UUID, login_digest: str, hint: str
) -> datetime:
    issued_at: datetime | None = (
        await session.execute(
            update(User)
            .where(User.id == user_id)
            .values(
                login_id_hash=login_digest,
                login_id_hint=hint,
                login_id_issued_at=func.now(),
                updated_at=text("now()"),
            )
            .returning(User.login_id_issued_at)
        )
    ).scalar_one()
    assert issued_at is not None  # set to now() just above
    return issued_at


async def get(session: AsyncSession, user_id: uuid.UUID) -> User | None:
    return await session.get(User, user_id)


async def list_by_ids(session: AsyncSession, user_ids: list[uuid.UUID]) -> list[User]:
    rows = await session.execute(
        select(User).where(User.id.in_(user_ids)).order_by(User.display_name, User.id)
    )
    return list(rows.scalars())


async def labels(session: AsyncSession, user_ids: list[uuid.UUID]) -> dict[uuid.UUID, str]:
    """Employee ID where there is one, else display name (what the floor and audit show)."""
    rows = await session.execute(
        select(User.id, func.coalesce(User.employee_id, User.display_name)).where(
            User.id.in_(user_ids)
        )
    )
    return {r[0]: r[1] for r in rows}
