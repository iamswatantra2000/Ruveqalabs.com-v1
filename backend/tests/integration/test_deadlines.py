"""Step 8: the customer's due date, the late list and the reminder emails."""

import asyncio
from collections.abc import Coroutine
from datetime import UTC, date, datetime, timedelta
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.db import make_engine, make_sessionmaker
from app.core.mail import Mail, MailError
from app.core.tenancy import TenantContext
from app.modules.ncr.reminders import Run, remind
from app.modules.ncr.service import plant_today
from scripts import send_reminders
from tests.helpers import APP_URL, Seeded, api_settings
from tests.integration.test_containment import _add_user, _sign_in
from tests.integration.test_customer_ready import _drafting
from tests.integration.test_import_columns import plant  # noqa: F401 - fixture
from tests.integration.test_imports import a, b, client  # noqa: F401 - fixtures
from tests.integration.test_ncr_flow import _ai, _ok

OWNER = "toolroom@supplier.example"


class Outbox:
    def __init__(self) -> None:
        self.mails: list[Mail] = []
        self.down = False

    async def send(self, mail: Mail) -> None:
        if self.down:
            raise MailError("the mail server answered 421")
        self.mails.append(mail)


def _run(t: Seeded, outbox: Outbox, days: int = 0) -> Run:
    """One daily run, `days` from now."""

    async def go() -> Run:
        engine = make_engine(APP_URL)
        try:
            ctx = TenantContext.of(t.tenant_id, list(t.plants.values()))
            now = datetime.now(UTC) + timedelta(days=days)
            url = "https://app.example/"
            return await remind(make_sessionmaker(engine), ctx, outbox, app_url=url, now=now)
        finally:
            await engine.dispose()

    return asyncio.run(go())


def _today(client: TestClient, url: str) -> date:  # noqa: F811
    return plant_today(_ok(client.get(url))["time_zone"])


def _action(client: TestClient, url: str, due: date, **more: Any) -> Any:  # noqa: F811
    body = {"kind": "corrective", "title": "Repair M-14", "owner": "Toolroom", "check": "500 ok"}
    return client.post(f"{url}/actions", json=body | {"due_on": str(due)} | more)


def test_the_customers_date_makes_an_8d_late_the_day_after(
    client: TestClient,  # noqa: F811
    plant: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    body = {"plant_id": str(plant.plants["MNS"]), "title": "Short shot", "customer": "OEM-B"}
    ncr = _ok(client.post("/ncrs", json=body | {"due_on": "2026-12-01"}))
    assert ncr["due_on"] == "2026-12-01" and ncr["late"]
    url = f"/ncrs/{ncr['id']}"
    today = _today(client, url)

    assert not _ok(client.put(f"{url}/due", json={"due_on": str(today)}))["late"]
    assert client.get("/ncrs/late").json()["items"] == []
    _ok(client.put(f"{url}/due", json={"due_on": str(today - timedelta(days=1))}))
    (late,) = client.get("/ncrs/late").json()["items"]
    assert (late["ncr_id"], late["days_late"], late["action_id"]) == (ncr["id"], 1, None)
    assert next(n for n in client.get("/ncrs").json()["items"] if n["id"] == ncr["id"])["late"]
    moves = [i for i in client.get(f"{url}/history").json()["items"] if "due" in i["action"]]
    assert moves[-1]["data"] == {"from": "2026-12-01", "to": str(today)}

    # The complaint form keeps it, and can clear it.
    assert _ok(client.put(url, json={"title": "Short shot"}))["due_on"] is None

    supervisor = _add_user(owner, plant, "production_supervisor", "SV04")
    _ok(client.put(f"{url}/due", json={"due_on": "2026-12-01"}))
    _sign_in(client, supervisor)
    assert len(client.get("/ncrs/late").json()["items"]) == 1
    assert client.put(f"{url}/due", json={"due_on": None}).status_code == 403
    _sign_in(client, b.email)
    assert client.get("/ncrs/late").json()["items"] == []
    assert client.put(f"{url}/due", json={"due_on": None}).status_code == 404


def test_the_owner_of_a_late_action_is_reminded_once_a_week_until_it_is_done(
    client: TestClient,  # noqa: F811
    plant: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _ai(monkeypatch, "")
    head = _add_user(owner, plant, "quality_head", "QH01")
    url = _drafting(client, plant)
    today = _today(client, url)
    assert _action(client, url, today, owner_email="not an address").status_code == 422
    assert _action(client, url, today, owner_email="a@b.co, c@d.co").status_code == 422
    _ok(_action(client, url, today, owner_email=OWNER.upper()))
    detail = _ok(_action(client, url, today, title="Audit the gate"))  # nobody to write to
    with_mail, without = detail["actions"]
    assert with_mail["owner_email"] == OWNER

    outbox = Outbox()
    assert _run(plant, outbox) == Run() and not outbox.mails  # due today is not late
    outbox.down = True
    assert _run(plant, outbox, 1) == Run(failed=1, no_email=1)
    outbox.down = False
    assert _run(plant, outbox, 1) == Run(sent=1, no_email=1)  # a failed one is tried again
    assert _run(plant, outbox, 1) == Run(already=1, no_email=1)
    assert _run(plant, outbox, 7) == Run(already=1, no_email=1)
    assert _run(plant, outbox, 8) == Run(sent=1, no_email=1)
    first, second = outbox.mails
    assert first.to == OWNER and first.subject.startswith("1 day late: Repair M-14 (NCR-MNS-")
    assert "8 days late" in second.subject
    assert f"https://app.example{url}" in first.text
    for secret in ("OEM-B", "HSG-40", "SN-03", "Short"):
        assert secret not in first.subject + first.text
    assert _run(b, outbox, 1) == Run()  # another company has nothing late

    said = [i for i in client.get(f"{url}/history").json()["items"] if "reminded" in i["action"]]
    assert len(said) == 2 and said[0]["who"] is None

    # Give the second action an address, stop the first.
    _ok(client.put(f"{url}/actions/{without['id']}/email", json={"email": "qa@x.example"}))
    _ok(client.put(f"{url}/actions/{with_mail['id']}/email", json={"email": None}))
    assert _run(plant, outbox, 8) == Run(sent=1, no_email=1)
    assert outbox.mails[-1].to == "qa@x.example"

    for d in ("D1", "D2", "D4", "D7", "D8"):
        _ok(client.put(f"{url}/report/{d}", json={"text": f"{d} by hand."}))
    _ok(client.post(f"{url}/submit"))
    _sign_in(client, head)
    _ok(client.post(f"{url}/review", json={"approve": True}))
    for x in (with_mail, without):
        _ok(client.post(f"{url}/actions/{x['id']}/done", json={"evidence": "500 of 500 clean"}))
    assert _run(plant, outbox, 15) == Run()
    r = client.put(f"{url}/actions/{without['id']}/email", json={"email": None})
    assert r.json()["error"]["code"] == "action_done"


def test_the_daily_job_finds_the_plants_itself(
    client: TestClient,  # noqa: F811
    plant: Seeded,  # noqa: F811
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _ai(monkeypatch, "")
    url = _drafting(client, plant)
    late = _today(client, url) - timedelta(days=3)
    _ok(_action(client, url, late, owner_email=OWNER))

    def job(**kw: Any) -> Coroutine[Any, Any, Run]:
        settings: Settings = api_settings(**kw)
        return send_reminders.run(plant.slug, settings)

    with pytest.raises(SystemExit, match="Email is off"):
        asyncio.run(job(smtp_url=""))
    (item,) = client.get("/ncrs/late").json()["items"]
    assert item["has_email"] and item["reminded_at"] is None and item["days_late"] == 3
    outbox = Outbox()
    monkeypatch.setattr(send_reminders, "make_mailer", lambda _: outbox)
    assert asyncio.run(job()) == Run(sent=1)
    assert len(outbox.mails) == 1
    (item,) = client.get("/ncrs/late").json()["items"]
    assert item["reminded_at"] and OWNER not in str(item)
