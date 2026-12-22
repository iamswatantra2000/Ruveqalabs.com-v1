"""SPC drift warnings end to end: the fake plant in database/seeds/demo_drift is loaded like any
file, and every warning and email is checked against the answer key its generator worked out."""

import importlib.util
import json
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.modules.drift import service as drift
from tests.helpers import Seeded, set_context
from tests.integration.test_containment import _add_user, _sign_in
from tests.integration.test_deadlines import Outbox
from tests.integration.test_import_columns import plant  # noqa: F401 - fixture
from tests.integration.test_imports import _as, a, b, client  # noqa: F401 - fixtures
from tests.integration.test_lots_and_machines import _load
from tests.integration.test_ncr_flow import _ok

DEMO = Path(__file__).resolve().parents[3] / "database" / "seeds" / "demo_drift"
KEY = json.loads((DEMO / "answer_key.json").read_text())
INDIA = ZoneInfo("Asia/Kolkata")
SAID = {
    "Operation": ("station", None, None),
    "Machine": ("machine", None, None),
    "FORCE": ("measurement", "Press force", "kN"),
    "TORQUE": ("measurement", "Screw torque", "Nm"),
    "BORE": ("measurement", "Bore diameter", "mm"),
    "TEMP": ("measurement", "Oil temperature", "°C"),
}


@pytest.fixture
def outbox(monkeypatch: pytest.MonkeyPatch) -> Outbox:
    box = Outbox()
    monkeypatch.setattr(drift, "make_mailer", lambda _: box)
    return box


@pytest.fixture
def line(
    client: TestClient,  # noqa: F811
    plant: Seeded,  # noqa: F811
    owner: psycopg.Connection,
    outbox: Outbox,
) -> Seeded:
    units = {v[1]: v[2] for v in SAID.values() if v[0] == "measurement"}
    with owner.transaction():
        set_context(owner, plant.tenant_id, plant.plant_ids)
        for name, limits in KEY["limits"].items():
            if limits:
                owner.execute(
                    "INSERT INTO process_limits "
                    "(tenant_id, plant_id, part_no, station, parameter, unit, low, high) "
                    "VALUES (%s, %s, 'PH-7', 'OP30', %s, %s, %s, %s)",
                    (plant.tenant_id, plant.plants["MNS"], name, units[name], *limits),
                )
    return plant


def _file(client: TestClient, t: Seeded, name: str, text: str | None = None) -> dict[str, Any]:  # noqa: F811
    said: dict[str, Any] = {"By": ("operator", None, None)} if name[:4] == "tool" else SAID
    return _load(client, t, text or (DEMO / name).read_text(), name, **said)


def _by_name(client: TestClient) -> dict[str, dict[str, Any]]:  # noqa: F811
    found = client.get("/drift").json()["open"]
    out = {w["parameter"].replace("_", " ").capitalize(): w for w in found}
    assert len(out) == len(found)
    return out


def _time(text: str) -> datetime:
    at = datetime.fromisoformat(text)
    return at if at.tzinfo else at.replace(tzinfo=INDIA)


def test_the_committed_files_are_what_the_generator_writes() -> None:
    spec = importlib.util.spec_from_file_location("demo_drift", DEMO / "generate.py")
    assert spec and spec.loader
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    for name, text in made.build().items():
        assert (DEMO / name).read_text() == text, name


def test_quiet_then_drifting_weeks_match_the_answer_key(
    client: TestClient,  # noqa: F811
    line: Seeded,
    outbox: Outbox,
) -> None:
    assert client.get("/drift").json()["plants"][0]["newest_at"] is None
    quiet = _file(client, line, "quiet.csv")
    got = client.get("/drift").json()
    (state,) = got["plants"]
    assert (state["watched"], state["learning"], state["checking"]) == (4, 0, False)
    assert got["open"] == [] and outbox.mails == []

    job = _file(client, line, "drifting.csv")
    found = _by_name(client)
    key = KEY["drifting.csv"]
    assert set(found) == {d["measurement"] for d in key["drifts"]}
    for d in key["drifts"]:
        w = found[d["measurement"]]
        assert w["kind"] == d["kind"]
        assert (w["now"] > w["normal"]) == (d["way"] == "up")
        off = _time(w["started_at"]) - _time(d["from"])
        assert abs(off.total_seconds()) < 30 * 3600, (d, off)
    outside = {"Press force": "FORCE", "Screw torque": "TORQUE"}
    for name, w in found.items():  # before the first bad part
        assert _time(w["found_at"]) < _time(key["first_outside"][outside[name]]), name
    assert client.get("/drift/count").json() == {"open": 2}

    # One email for both, with nothing in it that names a part.
    (mail,) = outbox.mails
    assert mail.to == line.email and "2 measurements" in mail.subject
    assert "1 of 1,875 parts is outside the limits." in mail.text
    assert "PH-7" not in mail.text and "PH7-" not in mail.text
    for w in found.values():
        assert f"/quality/drift/{w['id']}" in mail.text

    force = found["Press force"]
    url = f"/drift/{force['id']}"
    detail = client.get(url).json()
    assert detail["time_zone"] == "Asia/Kolkata" and 20 < len(detail["chart"]) <= 240
    parts = client.get(f"{url}/parts").json()
    assert parts["parts"] == force["parts"] and parts["outside"] == force["outside"] > 0
    assert parts["rows"][0]["outside"] and parts["rows"][0]["value"] > 53

    # The tool change arrives later: the torque warning now says so, and is still the same one.
    _file(client, line, "tool_changes.csv")
    torque = _by_name(client)["Screw torque"]
    assert torque["id"] == found["Screw torque"]["id"] and torque["after_change"]
    (change,) = client.get(f"/drift/{torque['id']}").json()["changes"]
    assert (change["kind"], change["before"], change["after"]) == ("tool", "BIT-4", "BIT-5")
    assert len(outbox.mails) == 1

    # Rolled back: the warnings go with the data they rested on.
    _ok(client.post(f"/imports/{job['id']}/rollback"))
    assert client.get("/drift").json()["open"] == []
    assert client.get(url).json()["status"] == "removed"
    assert quiet["status"] == "ready"


def test_checking_a_warning_makes_the_values_the_new_normal(
    client: TestClient,  # noqa: F811
    line: Seeded,
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
    outbox: Outbox,
) -> None:
    supervisor = _add_user(owner, line, "production_supervisor", "SV04")
    head, _, rest = (DEMO / "drifting.csv").read_text().partition("\n")
    rows = rest.splitlines()
    _file(client, line, "drifting.csv", "\n".join([head, *rows[:3500]]) + "\n")
    found = _by_name(client)
    w = found["Screw torque"]
    url = f"/drift/{w['id']}"

    _sign_in(client, supervisor)  # may look, may not close
    assert client.get(url).status_code == 200
    assert client.post(f"{url}/checked", json={"reason": "Fine"}).status_code == 403
    _as(client, b)  # another company
    assert client.get(url).status_code == 404
    assert client.get(f"{url}/parts").status_code == 404
    assert client.post(f"{url}/checked", json={"reason": "Fine"}).status_code == 404
    assert client.get("/drift").json()["open"] == []
    _as(client, line)

    ncr = {"ncr_id": str(b.ncrs["MNS"]), "reason": "NCR raised"}
    assert client.post(f"{url}/checked", json=ncr).status_code == 404
    done = _ok(client.post(f"{url}/checked", json={"reason": "New bit, torque is fine"}))
    assert (done["status"], done["reason"]) == ("checked", "New bit, torque is fine")
    assert client.post(f"{url}/checked", json={"reason": "Again"}).status_code == 409
    assert _by_name(client).keys() == found.keys() - {"Screw torque"}

    # The rest of the file is at the same new level: nothing new to say about the torque.
    _file(client, line, "drifting.csv", "\n".join([head, *rows[3500:]]) + "\n")
    got = client.get("/drift").json()
    assert "Screw torque" not in _by_name(client)
    assert [x["id"] for x in got["checked"]] == [w["id"]]
    assert len(outbox.mails) == 1


def test_an_email_is_tried_again_and_can_be_switched_off(
    client: TestClient,  # noqa: F811
    line: Seeded,
    owner: psycopg.Connection,
    outbox: Outbox,
) -> None:
    off = _add_user(owner, line, "quality_engineer", "QE09")
    _add_user(owner, line, "process_engineer", "PE01")  # sees it in the app, gets no email
    _sign_in(client, off)
    assert client.get("/drift").json()["emails_on"]
    assert client.put("/drift/emails", json={"on": False}).status_code == 204
    assert not client.get("/drift").json()["emails_on"]
    _as(client, line)
    assert client.get("/drift").json()["emails_on"]

    outbox.down = True
    _file(client, line, "drifting.csv")
    assert len(_by_name(client)) == 2 and outbox.mails == []
    outbox.down = False
    _file(client, line, "tool_changes.csv")  # the next check
    assert [m.to for m in outbox.mails] == [line.email]


def test_a_check_that_was_lost_is_picked_up(
    client: TestClient,  # noqa: F811
    line: Seeded,
    outbox: Outbox,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def restart(*_: object) -> None: ...

    with monkeypatch.context() as m:
        m.setattr(drift, "check", restart)
        _file(client, line, "drifting.csv")
        assert client.get("/drift").json()["plants"][0]["checking"]
    client.get("/drift")
    assert len(_by_name(client)) == 2

    # A check that breaks says nothing wrong, keeps waiting and isn't tried at every click.
    async def broken(*_: object, **__: object) -> None:
        raise RuntimeError("boom")

    with monkeypatch.context() as m:
        m.setattr(drift, "_check", broken)
        _file(client, line, "tool_changes.csv")
    assert not _by_name(client)["Screw torque"]["after_change"]


def test_an_ncr_raised_from_a_warning_can_be_traced(
    client: TestClient,  # noqa: F811
    line: Seeded,
) -> None:
    # The parts name no tool, only the tool-change file does: the trace takes it from there.
    _file(client, line, "drifting.csv")
    _file(client, line, "tool_changes.csv")
    force = _by_name(client)["Press force"]
    rows = client.get(f"/drift/{force['id']}/parts?limit=500").json()["rows"]
    serials = [r["serial_no"] for r in rows if r["outside"]]
    body = {"plant_id": str(line.plants["MNS"]), "title": "Press force", "investigate": True}
    r = client.post("/ncrs", json=body | {"serials": serials})
    assert r.status_code == 201, r.text
    ncr = r.json()["id"]
    trace = client.get(f"/ncrs/{ncr}/trace")
    assert trace.status_code == 200, trace.text
    assert {c["value"] for c in trace.json()["candidates"]} == {"BIT-5"}

    r = client.post(f"/drift/{force['id']}/checked", json={"reason": "Raised it", "ncr_id": ncr})
    assert r.status_code == 200 and r.json()["ncr_id"] == ncr

    # Once the warning names the NCR, the suggestion starts when the press began to creep, not
    # at the screw bit change; the bit's run is still there to pick.
    after = client.get(f"/ncrs/{ncr}/trace").json()
    first = after["candidates"][0]
    assert first["id"] == "drift" and first["from_ts"] <= force["started_at"]
    assert first["label"] == "Press force at OP30 is creeping up" and not first["missing"]
    assert after["suggested"]["candidate"]["id"] == "drift"
    assert first["from_ts"] < after["candidates"][1]["from_ts"]
    assert after["suggested"]["parts"] > trace.json()["suggested"]["parts"]
