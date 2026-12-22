"""Error alerts: one plain email per kind of error, no personal data, never breaks a request."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.core import alerts
from app.core.config import get_settings
from app.core.mail import Mail
from app.main import create_app


@pytest.fixture(autouse=True)
def _fresh() -> Iterator[None]:
    alerts._last_sent.clear()
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_route_hides_ids_but_keeps_short_segments() -> None:
    path = "/api/v1/ncrs/3f2a9c1e-0b7d-4e55-9a1f-2c8d7e6b5a40/parts/BRK-220-0042/42"
    assert alerts.route_of(path) == "/api/v1/ncrs/:id/parts/:id/:id"


def test_same_kind_of_error_is_sent_once_per_window() -> None:
    key = ("RuntimeError", "/api/x")
    assert alerts.should_send(key, 15, now=1000.0)
    assert not alerts.should_send(key, 15, now=1000.0 + 14 * 60)
    assert alerts.should_send(("ValueError", "/api/x"), 15, now=1001.0)  # other kind: own window
    assert alerts.should_send(key, 15, now=1000.0 + 15 * 60)


def _app_with_boom(monkeypatch: pytest.MonkeyPatch, sent: list[Mail], **env: str) -> TestClient:
    for k, v in env.items():
        monkeypatch.setenv(k, v)

    class Recorder:
        async def send(self, mail: Mail) -> None:
            sent.append(mail)

    monkeypatch.setattr(alerts, "make_mailer", lambda _s: Recorder())
    app = create_app()

    @app.get("/api/ncrs/{ncr_id}")
    def boom(ncr_id: str) -> None:
        raise RuntimeError(f"part BRK-220-0042 operator Ravi on {ncr_id}")

    return TestClient(app)


def test_unhandled_error_emails_once_without_personal_data(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[Mail] = []
    client = _app_with_boom(monkeypatch, sent, ALERT_EMAIL="ops@example.com", SMTP_URL="log")

    first = client.get("/api/ncrs/NCR-2026-0001")
    client.get("/api/ncrs/NCR-2026-0002")

    assert first.status_code == 500
    assert len(sent) == 1  # second failure of the same kind is not emailed
    mail = sent[0]
    assert mail.to == "ops@example.com"
    assert "RuntimeError" in mail.subject and "/api/ncrs/:id" in mail.subject
    assert first.headers["x-request-id"] in mail.text
    for secret in ("BRK-220-0042", "Ravi", "NCR-2026-0001"):
        assert secret not in mail.subject and secret not in mail.text


def test_no_email_unless_alert_email_and_smtp_are_set(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[Mail] = []
    monkeypatch.delenv("ALERT_EMAIL", raising=False)
    client = _app_with_boom(monkeypatch, sent, SMTP_URL="log")
    assert client.get("/api/ncrs/1").status_code == 500
    assert sent == []
