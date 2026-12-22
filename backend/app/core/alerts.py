"""Error alerts: an email to the people who run the app when the API fails unexpectedly.

On by setting both ALERT_EMAIL and SMTP_URL; otherwise the error is only in the log (it always is).
One email per kind of error (exception type + route) per ALERT_EVERY_MINUTES, so a broken page
that fails a hundred times sends one email, not a hundred.

No personal or plant data goes in an alert: only the exception type, the route with IDs replaced,
the request ID (to find the full error in the log) and the time. Never the exception message,
which can carry part numbers, names or query values.
"""

import asyncio
import logging
import re
import time
from datetime import UTC, datetime

from app.core.config import Settings, get_settings
from app.core.mail import Mail, MailError, make_mailer

logger = logging.getLogger(__name__)

# Path segments that look like IDs become ":id": all digits, or 4+ characters with a digit
# (UUIDs, serials like BRK-220-0042). Short ones such as "v1" stay.
_ID_SEGMENT = re.compile(r"^(\d+|(?=.*\d)[A-Za-z0-9_.:-]{4,})$")
_last_sent: dict[tuple[str, str], float] = {}


def route_of(path: str) -> str:
    """'/api/ncrs/3f2a…/parts/BRK-220-0042' -> '/api/ncrs/:id/parts/:id'."""
    return "/".join(":id" if _ID_SEGMENT.match(s) else s for s in path.split("/"))


def should_send(key: tuple[str, str], every_minutes: int, now: float) -> bool:
    last = _last_sent.get(key)
    if last is not None and now - last < every_minutes * 60:
        return False
    _last_sent[key] = now
    return True


def build_alert(settings: Settings, exc_type: str, route: str, request_id: str) -> Mail:
    when = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    return Mail(
        to=settings.alert_email,
        subject=f"[Ruveqalabs {settings.app_env}] API error: {exc_type} on {route}",
        text=(
            f"The API hit an unexpected error.\n\n"
            f"What:       {exc_type}\n"
            f"Where:      {route}\n"
            f"When:       {when}\n"
            f"Request ID: {request_id}\n\n"
            f"The full error is in the API log under this request ID.\n"
            f"Runbook: docs/runbooks/error-alert.md\n"
            f"More errors of this kind are not emailed for {settings.alert_every_minutes} minutes."
        ),
    )


async def _send(settings: Settings, mail: Mail) -> None:
    mailer = make_mailer(settings)
    if mailer is None:
        return
    try:
        await mailer.send(mail)
    except MailError as exc:  # an alert must never break the request or crash the server
        logger.warning("error alert not sent: %s", exc)


def report_error(exc: BaseException, path: str, request_id: str) -> None:
    """Called for every unhandled API error. Returns at once; any email goes in the background."""
    settings = get_settings()
    if not (settings.alert_email and settings.smtp_url):
        return
    key = (type(exc).__name__, route_of(path))
    if not should_send(key, settings.alert_every_minutes, time.monotonic()):
        return
    mail = build_alert(settings, key[0], key[1], request_id)
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:  # no event loop (should not happen inside a request)
        return
    task = loop.create_task(_send(settings, mail))
    _tasks.add(task)  # keep a reference so the task is not garbage-collected mid-send
    task.add_done_callback(_tasks.discard)


_tasks: set[asyncio.Task[None]] = set()
