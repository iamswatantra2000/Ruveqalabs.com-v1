"""SQL for the waitlist module's own table (global, not tenant-scoped)."""

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.waitlist.models import WaitlistEntry


async def add(session: AsyncSession, email: str, role: str) -> tuple[WaitlistEntry, bool]:
    """Insert once per email. Returns (entry, created); a repeat returns the first entry."""
    inserted = await session.execute(
        pg_insert(WaitlistEntry)
        .values(email=email, role=role)
        .on_conflict_do_nothing(index_elements=[WaitlistEntry.email])
        .returning(WaitlistEntry)
    )
    entry = inserted.scalar_one_or_none()
    if entry is not None:
        return entry, True
    existing = await session.execute(select(WaitlistEntry).where(WaitlistEntry.email == email))
    return existing.scalar_one(), False
