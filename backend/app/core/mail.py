"""Outgoing email. SMTP_URL decides: empty = email is off, "log" = write to the log only,
"smtp://user:password@host:587" (STARTTLS) or "smtps://user:password@host:465" = send."""

import logging
import smtplib
import ssl
from dataclasses import dataclass
from email.message import EmailMessage
from typing import Protocol
from urllib.parse import unquote, urlsplit

import anyio

from app.core.config import Settings

logger = logging.getLogger(__name__)
TIMEOUT_SECONDS = 20


class MailError(Exception):
    """The mail server refused the message or couldn't be reached."""


@dataclass(frozen=True, slots=True)
class Mail:
    to: str
    subject: str
    text: str


class Mailer(Protocol):
    async def send(self, mail: Mail) -> None: ...  # raises MailError


class LogMailer:
    """Sends nothing. The address stays out of the log: it is personal data."""

    async def send(self, mail: Mail) -> None:
        logger.info("email not sent (SMTP_URL=log): %s", mail.subject)


class SmtpMailer:
    def __init__(self, url: str, sender: str) -> None:
        at = urlsplit(url)
        if at.scheme not in ("smtp", "smtps") or not at.hostname:
            raise ValueError("SMTP_URL must be smtp://user:password@host:587 or smtps://…:465")
        self._implicit_tls = at.scheme == "smtps"
        self._host = at.hostname
        self._port = at.port or (465 if self._implicit_tls else 587)
        self._user, self._password = unquote(at.username or ""), unquote(at.password or "")
        self._sender = sender

    async def send(self, mail: Mail) -> None:
        await anyio.to_thread.run_sync(self._send, mail)

    def _send(self, mail: Mail) -> None:
        msg = EmailMessage()
        msg["From"], msg["To"] = self._sender, mail.to
        msg["Subject"] = " ".join(mail.subject.split())  # a line break would end the headers
        msg["Auto-Submitted"] = "auto-generated"
        msg.set_content(mail.text)
        tls = ssl.create_default_context()
        try:
            if self._implicit_tls:
                server: smtplib.SMTP = smtplib.SMTP_SSL(
                    self._host, self._port, timeout=TIMEOUT_SECONDS, context=tls
                )
            else:
                server = smtplib.SMTP(self._host, self._port, timeout=TIMEOUT_SECONDS)
            with server:
                if not self._implicit_tls:
                    server.starttls(context=tls)  # never send a password or a name in the clear
                if self._user:
                    server.login(self._user, self._password)
                server.send_message(msg)
        except smtplib.SMTPResponseException as exc:
            raise MailError(f"the mail server answered {exc.smtp_code}") from exc
        except (OSError, smtplib.SMTPException) as exc:
            raise MailError(type(exc).__name__) from exc


def make_mailer(settings: Settings) -> Mailer | None:
    """None while email is off."""
    if not settings.smtp_url:
        return None
    if settings.smtp_url == "log":
        return LogMailer()
    return SmtpMailer(settings.smtp_url, settings.email_from)
