"""Outgoing email: what is sent, over what, and what happens when it can't be."""

import asyncio
import smtplib
from datetime import UTC, date, datetime
from typing import Any

import pytest

from app.core.mail import LogMailer, Mail, MailError, SmtpMailer, make_mailer
from app.modules.ncr.service import plant_today
from app.modules.notifications.service import round_of
from tests.helpers import api_settings


class FakeServer:
    calls: list[str] = []
    sent: list[Any] = []
    refuse = False

    def __init__(self, host: str, port: int, timeout: int) -> None:
        self.calls.append(f"{host}:{port}")

    def __enter__(self) -> "FakeServer":
        return self

    def __exit__(self, *_: object) -> None: ...

    def starttls(self, context: object) -> None:
        self.calls.append("tls")

    def login(self, user: str, password: str) -> None:
        self.calls.append(f"login {user} {password}")

    def send_message(self, msg: Any) -> None:
        if self.refuse:
            raise smtplib.SMTPRecipientsRefused({"a@b.example": (550, b"a@b.example unknown")})
        self.sent.append(msg)


@pytest.fixture
def server(monkeypatch: pytest.MonkeyPatch) -> type[FakeServer]:
    FakeServer.calls, FakeServer.sent, FakeServer.refuse = [], [], False
    monkeypatch.setattr(smtplib, "SMTP", FakeServer)
    return FakeServer


def test_email_is_off_until_a_server_is_set() -> None:
    assert make_mailer(api_settings(smtp_url="")) is None
    assert isinstance(make_mailer(api_settings(smtp_url="log")), LogMailer)
    with pytest.raises(ValueError):
        make_mailer(api_settings(smtp_url="mail.example.com"))


def test_it_encrypts_before_signing_in_and_a_title_cannot_add_headers(
    server: type[FakeServer],
) -> None:
    mailer = SmtpMailer("smtp://me%40x.example:p%2Fw@mail.example:587", "no-reply@x.example")
    asyncio.run(mailer.send(Mail("a@b.example", "Late\r\nBcc: spy@x.example", "Hello")))
    assert server.calls == ["mail.example:587", "tls", "login me@x.example p/w"]
    (msg,) = server.sent
    assert msg["Subject"] == "Late Bcc: spy@x.example" and msg["Bcc"] is None
    assert (msg["From"], msg["To"]) == ("no-reply@x.example", "a@b.example")


def test_a_refusal_is_a_mail_error_without_the_address(server: type[FakeServer]) -> None:
    server.refuse = True
    with pytest.raises(MailError) as e:
        asyncio.run(
            SmtpMailer("smtp://mail.example", "x@x.example").send(Mail("a@b.example", "", ""))
        )
    assert "a@b.example" not in str(e.value)


def test_the_plants_own_calendar_decides_the_date() -> None:
    now = datetime(2026, 12, 18, 20, 0, tzinfo=UTC)  # 01:30 the next day in India
    assert plant_today("Asia/Kolkata", now) == date(2026, 12, 19)
    assert plant_today("America/Chicago", now) == date(2026, 12, 18)


def test_one_reminder_the_first_day_then_one_a_week() -> None:
    assert [round_of(d) for d in (1, 2, 7, 8, 14, 15)] == [0, 0, 0, 1, 1, 2]
