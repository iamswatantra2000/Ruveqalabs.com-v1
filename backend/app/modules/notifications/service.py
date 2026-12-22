"""Public interface of the notifications module; the only thing other modules may import.

Callers (ncr.reminders, drift) decide what to say and own the transaction; this sends each email
once and remembers it."""

import uuid
from datetime import UTC, date, datetime
from typing import Literal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.mail import Mail, Mailer, MailError
from app.modules.notifications import repository
from app.modules.notifications.models import Reminder

EVERY_DAYS = 7
Sent = Literal["sent", "failed", "already"]


def round_of(days_late: int) -> int:
    """0 from the first late day, 1 from the eighth, and so on."""
    return (days_late - 1) // EVERY_DAYS


async def send_once(
    s: AsyncSession,
    mailer: Mailer,
    mail: Mail,
    *,
    tenant_id: uuid.UUID,
    plant_id: uuid.UUID,
    action_id: uuid.UUID,
    due_on: date,
    days_late: int,
) -> Sent:
    """Send this round's reminder unless it went out already. A failed one is tried again on
    the next run. If the database fails right after sending, that one email can repeat."""
    await repository.lock_action(s, action_id)
    round_ = round_of(days_late)
    row = await repository.get(s, action_id, due_on, round_)
    if row and row.status == "sent":
        return "already"
    error = None
    try:
        await mailer.send(mail)
    except MailError as exc:
        error = str(exc)[:500]
    if row is None:
        row = Reminder(
            tenant_id=tenant_id, plant_id=plant_id, action_id=action_id, due_on=due_on, round=round_
        )
        s.add(row)
    row.email, row.status = mail.to, "failed" if error else "sent"
    row.error, row.tried_at = error, datetime.now(UTC)
    await s.flush()
    return "failed" if error else "sent"


async def last_sent(s: AsyncSession, action_ids: list[uuid.UUID]) -> dict[uuid.UUID, datetime]:
    """When each action's owner was last reminded."""
    return await repository.last_sent(s, action_ids) if action_ids else {}


# ---- Drift warnings ---------------------------------------------------------------------------


async def not_told(
    s: AsyncSession, warning_ids: list[uuid.UUID], user_ids: list[uuid.UUID]
) -> dict[uuid.UUID, list[uuid.UUID]]:
    """person -> the warnings they should still hear about. Nobody who switched the emails off."""
    if not warning_ids or not user_ids:
        return {}
    told = await repository.told(s, warning_ids)
    off = await repository.drift_off(s, user_ids)
    out = {u: [w for w in warning_ids if (w, u) not in told] for u in user_ids if u not in off}
    return {u: ws for u, ws in out.items() if ws}


async def send_drift(
    s: AsyncSession,
    mailer: Mailer,
    mail: Mail,
    *,
    tenant_id: uuid.UUID,
    plant_id: uuid.UUID,
    user_id: uuid.UUID,
    warning_ids: list[uuid.UUID],
) -> bool:
    """One email about these warnings. A failed one is tried again at the plant's next check."""
    error = None
    try:
        await mailer.send(mail)
    except MailError as exc:
        error = str(exc)[:500]
    row = {
        "tenant_id": tenant_id, "plant_id": plant_id, "user_id": user_id,
        "status": "failed" if error else "sent", "error": error, "tried_at": datetime.now(UTC),
    }  # fmt: skip
    await repository.save_told(s, [row | {"warning_id": w} for w in warning_ids])
    return error is None


async def drift_emails_on(s: AsyncSession, user_id: uuid.UUID) -> bool:
    return not await repository.drift_off(s, [user_id])


async def set_drift_emails(
    s: AsyncSession, tenant_id: uuid.UUID, user_id: uuid.UUID, on: bool
) -> None:
    await repository.set_drift_off(s, tenant_id, user_id, not on)
