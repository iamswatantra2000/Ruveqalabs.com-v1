"""Emails the owners of late actions. Run once a day: scripts/send_reminders.py."""

from dataclasses import dataclass
from datetime import datetime

from app.core.db import Sessions, tenant_transaction
from app.core.mail import Mail, Mailer
from app.core.tenancy import TenantContext
from app.modules.audit import service as audit
from app.modules.ncr.service import LateItem, find_late
from app.modules.notifications import service as notifications


@dataclass(slots=True)
class Run:
    sent: int = 0
    failed: int = 0
    already: int = 0
    no_email: int = 0


def write(item: LateItem, app_url: str) -> Mail:
    """Only what the owner needs. An owner can be a supplier, so no customer, part or cause."""
    days = f"{item.days_late} day{'' if item.days_late == 1 else 's'}"
    due = item.due_on.strftime("%-d %B %Y")
    return Mail(
        to=item.owner_email or "",
        subject=f"{days} late: {item.title} ({item.number})",
        text=(
            f"Hello {item.owner},\n\n"
            f"This action was due on {due}. It is {days} late.\n\n"
            f"{item.title}\n\n"
            f"It belongs to {item.number}: {app_url.rstrip('/')}/ncrs/{item.ncr_id}\n"
            "If you can't sign in, tell the quality engineer when it is done.\n\n"
            "You get this because you are named as the owner. It comes again every "
            f"{notifications.EVERY_DAYS} days until the action is marked done.\n"
        ),
    )


async def remind(
    sessions: Sessions,
    ctx: TenantContext,
    mailer: Mailer,
    *,
    app_url: str,
    now: datetime | None = None,
) -> Run:
    run = Run()
    async with tenant_transaction(sessions, ctx) as s:
        late = [x for x in await find_late(s, list(ctx.plant_ids), now=now) if x.action_id]
    for item in late:
        if not item.owner_email or not item.action_id:
            run.no_email += 1
            continue
        # One transaction each, so a later failure can't undo what was sent.
        async with tenant_transaction(sessions, ctx) as s:
            got = await notifications.send_once(
                s,
                mailer,
                write(item, app_url),
                tenant_id=ctx.tenant_id,
                plant_id=item.plant_id,
                action_id=item.action_id,
                due_on=item.due_on,
                days_late=item.days_late,
            )
            if got == "sent":
                await audit.record(
                    s,
                    tenant_id=ctx.tenant_id,
                    plant_id=item.plant_id,
                    action="capa.owner_reminded",
                    entity_type="ncr",
                    entity_id=item.ncr_id,
                    actor_type="system",
                    data={"action_id": str(item.action_id), "title": item.title},
                )
        setattr(run, got, getattr(run, got) + 1)
    return run
