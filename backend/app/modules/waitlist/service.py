"""Public interface of the waitlist module; the only thing other modules may import."""

from dataclasses import dataclass

from redis.asyncio import Redis

from app.core.db import Sessions, unscoped_transaction
from app.core.errors import AppError
from app.modules.waitlist import repository

# Per IP, per hour. Generous for an office behind one NAT, tight for a script.
JOINS_PER_HOUR = 10

TOO_MANY = AppError(
    429, "too_many_requests", "Too many sign-ups from this network. Try again in an hour."
)


@dataclass(frozen=True, slots=True)
class Ticket:
    ticket: str
    position: int
    already_joined: bool


def ticket_id(position: int, year: int) -> str:
    return f"WL-{year}-{position:04d}"


async def _limit(redis: Redis, ip: str | None) -> None:
    key = f"waitlist:ip:{ip or 'unknown'}"
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, 3600)
    if count > JOINS_PER_HOUR:
        raise TOO_MANY


async def join(
    sessions: Sessions, redis: Redis, *, email: str, role: str, ip: str | None
) -> Ticket:
    """Add an email to the waitlist once. `email` arrives normalised (trimmed, lower case)."""
    await _limit(redis, ip)
    # Global table, no tenant: the unscoped transaction is the right one (no RLS involved).
    async with unscoped_transaction(sessions) as s:
        entry, created = await repository.add(s, email, role)
    return Ticket(ticket_id(entry.position, entry.created_at.year), entry.position, not created)
