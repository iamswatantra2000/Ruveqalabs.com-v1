"""Rlabs Studio over HTTP and Postgres: loading files, versions, rights, plants and companies.
What the reader and the checks find is tested in tests/unit/test_studio.py."""

import json
import uuid
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import psycopg
import pytest
import redis
from fastapi.testclient import TestClient

from app.core.permissions import Role
from app.main import create_app
from tests.helpers import (
    Seeded,
    api_settings,
    login_digest_for,
    login_id_for,
    seed_tenant,
    set_context,
)

SEEDS = Path(__file__).resolve().parents[3] / "database" / "seeds" / "demo_mes"
KEY = json.loads((SEEDS / "answer_key.json").read_text())


@pytest.fixture
def client(r: redis.Redis) -> Iterator[TestClient]:
    with TestClient(create_app(api_settings(storage_backend="memory"))) as c:
        yield c


def _sign_in(client: TestClient, email: str) -> None:
    client.cookies.clear()
    resp = client.post("/auth/sign-in", json={"employee_id": login_id_for(email)})
    assert resp.status_code == 200, resp.text


def _add(owner: psycopg.Connection, t: Seeded, who: str, role: str, plant: str = "MNS") -> str:
    email = f"{who}@{t.slug}.example"
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        uid = owner.execute(
            "INSERT INTO users (tenant_id, email, display_name, state, login_id_hash, "
            "login_id_hint, login_id_issued_at) VALUES (%s, %s, %s, 'active', %s, %s, now()) "
            "RETURNING id",
            (t.tenant_id, email, who, login_digest_for(email), login_id_for(email)[-4:]),
        ).fetchone()[0]  # type: ignore[index]
        owner.execute(
            "INSERT INTO memberships (tenant_id, user_id, plant_id, roles) VALUES (%s, %s, %s, %s)",
            (t.tenant_id, uid, t.plants[plant], [role]),
        )
    return email


def _engineer(owner: psycopg.Connection, t: Seeded, plant: str = "MNS") -> str:
    """Someone from IT: the only role that opens Studio."""
    return _add(owner, t, f"it-{plant.lower()}", "mes_engineer", plant)


def _load(client: TestClient, plant: uuid.UUID, name: str) -> Any:
    return client.post(
        "/studio/files",
        data={"plant_id": str(plant)},
        files={"file": (name, (SEEDS / name).read_bytes())},
    )


def _stations(client: TestClient) -> dict[str, dict[str, Any]]:
    lines = client.get("/studio/lines").json()["lines"]
    return {s["code"]: s for x in lines for s in x["stations"]}


def test_load_a_line_and_open_a_station(client: TestClient, owner: psycopg.Connection) -> None:
    t = seed_tenant(owner)
    _sign_in(client, _engineer(owner, t))
    assert client.get("/studio/lines").json() == {"lines": []}

    resp = _load(client, t.plants["MNS"], "line3-processes.xml")
    assert resp.status_code == 201, resp.text
    assert all(s["new"] for s in resp.json()["stations"])
    rows = _stations(client)
    assert {c: s["steps"] for c, s in rows.items()} == KEY["line"]["steps"]
    assert {c: s["findings"] for c, s in rows.items() if s["findings"]} == {"ST20": 1, "ST40": 2}

    st = client.get(f"/studio/stations/{rows['ST40']['process_id']}").json()
    assert (st["name"], st["version"]["number"], st["plant_code"]) == ("Torque station", 8, "MNS")
    assert [f["kind"] for f in st["findings"]] == ["never_back", "never_released"]
    fails = next(v for v in st["values"] if v["name"] == "fail_count")
    assert fails["label"] == "Fail count"
    assert fails["changed_by"] == [{"step_id": "check_torque", "how": "add"}]
    assert {"step_id": "hold_station", "how": "read"} in fails["used_by"]


def test_versions_are_kept_and_the_same_one_is_saved_once(
    client: TestClient, owner: psycopg.Connection
) -> None:
    t = seed_tenant(owner)
    _sign_in(client, _engineer(owner, t))
    mns = t.plants["MNS"]
    _load(client, mns, "line3-processes.xml")
    again = _load(client, mns, "line3-processes.xml")
    assert again.status_code == 201 and not any(s["new"] for s in again.json()["stations"])
    # Two files with version 7: before and after the upgrade. Both are kept.
    _load(client, mns, "st40-v7.xml")
    _load(client, mns, "st40-v7-after-upgrade.xml")

    pid = _stations(client)["ST40"]["process_id"]
    st = client.get(f"/studio/stations/{pid}").json()
    assert [v["number"] for v in st["versions"]] == [8, 7, 7]
    assert st["version"]["number"] == 8  # the highest one opens, not the last one loaded
    old = next(v for v in st["versions"] if v["file_name"] == "st40-v7.xml")
    seven = client.get(f"/studio/stations/{pid}", params={"version": old["id"]}).json()
    assert seven["findings"] == [] and "scrap_part" in [s["id"] for s in seven["steps"]]
    other = client.get(f"/studio/stations/{pid}", params={"version": str(uuid.uuid4())})
    assert other.status_code == 404


def test_a_bad_file_saves_nothing(client: TestClient, owner: psycopg.Connection) -> None:
    t = seed_tenant(owner)
    _sign_in(client, _engineer(owner, t))
    resp = _load(client, t.plants["MNS"], KEY["broken"]["file"])
    assert resp.status_code == 422
    assert resp.json()["error"]["station"] == KEY["broken"]["stops_in"]
    assert client.get("/studio/lines").json() == {"lines": []}
    big = client.post(
        "/studio/files",
        data={"plant_id": str(t.plants["MNS"])},
        files={"file": ("big.xml", b"x" * (5 * 1024 * 1024 + 1))},
    )
    assert big.status_code == 413


def test_rights_plants_and_companies(client: TestClient, owner: psycopg.Connection) -> None:
    a, b = seed_tenant(owner, ("MNS", "PUN")), seed_tenant(owner)
    _sign_in(client, _engineer(owner, a))
    _load(client, a.plants["MNS"], "line3-processes.xml")
    pid = _stations(client)["ST40"]["process_id"]

    # Another company, and a colleague of another plant: nothing there, and not even a hint of it.
    for email in (_engineer(owner, b), _engineer(owner, a, "PUN")):
        _sign_in(client, email)
        assert client.get("/studio/lines").json() == {"lines": []}
        assert client.get(f"/studio/stations/{pid}").status_code == 404
        assert _load(client, a.plants["MNS"], "st40-v7.xml").status_code == 403
    assert _load(client, a.plants["PUN"], "st40-v7.xml").status_code == 201


@pytest.mark.parametrize("role", [r.value for r in Role if r is not Role.MES_ENGINEER])
def test_studio_is_for_it_only(client: TestClient, owner: psycopg.Connection, role: str) -> None:
    t = seed_tenant(owner)
    _sign_in(client, _add(owner, t, "someone", role))
    assert client.get("/studio/lines").status_code == 403
    assert client.get(f"/studio/stations/{uuid.uuid4()}").status_code == 403
    assert _load(client, t.plants["MNS"], "st40-v7.xml").status_code == 403


def test_it_opens_nothing_but_studio(client: TestClient, owner: psycopg.Connection) -> None:
    t = seed_tenant(owner)
    _sign_in(client, _engineer(owner, t))
    (plant,) = client.get("/auth/me").json()["plants"]
    assert plant["permissions"] == {"edit_process": "do"}
    for path in ("/ncrs", "/imports", "/capability", "/pareto", "/drift/count", "/suppliers"):
        assert client.get(path).status_code in (403, 404), path


def test_a_saved_version_cannot_be_changed(
    client: TestClient, owner: psycopg.Connection, app_conn: psycopg.Connection
) -> None:
    t = seed_tenant(owner)
    _sign_in(client, _engineer(owner, t))
    _load(client, t.plants["MNS"], "st40-v7.xml")
    for sql in ("UPDATE studio_versions SET number = 9", "DELETE FROM studio_versions"):
        with pytest.raises(psycopg.errors.InsufficientPrivilege), app_conn.transaction():
            set_context(app_conn, t.tenant_id, t.plant_ids)
            app_conn.execute(sql)
    with app_conn.transaction():
        set_context(app_conn, t.tenant_id, t.plant_ids)
        events = app_conn.execute(
            "SELECT data FROM audit_events WHERE action = 'studio.file_loaded'"
        ).fetchall()
    assert [e[0]["new"] for e in events] == [["ST40 v7"]]


def test_the_welcome_is_for_each_person_once(client: TestClient, owner: psycopg.Connection) -> None:
    t = seed_tenant(owner, ("MNS", "PUN"))
    first, second = _engineer(owner, t), _engineer(owner, t, "PUN")
    _sign_in(client, first)
    assert client.get("/studio/welcome").json() == {"seen": False}
    for _ in range(2):  # a second tab at the same moment is no problem
        assert client.post("/studio/welcome").status_code == 204
    _sign_in(client, first)  # another computer, another session
    assert client.get("/studio/welcome").json() == {"seen": True}
    _sign_in(client, second)
    assert client.get("/studio/welcome").json() == {"seen": False}
    _sign_in(client, t.email)  # not from IT
    assert client.post("/studio/welcome").status_code == 403


def _parts(client: TestClient, pid: str, data: bytes | None = None) -> Any:
    body = data if data is not None else (SEEDS / "past-parts-st40.csv").read_bytes()
    return client.post(f"/studio/stations/{pid}/parts", files={"file": ("parts.csv", body)})


def test_compare_two_versions(client: TestClient, owner: psycopg.Connection) -> None:
    t = seed_tenant(owner)
    _sign_in(client, _engineer(owner, t))
    for f in ("line3-processes.xml", "st40-v7.xml", "st40-v7-after-upgrade.xml"):
        _load(client, t.plants["MNS"], f)
    row = _stations(client)["ST40"]
    pid = row["process_id"]
    assert row["versions"] == 3
    ids = {
        v["file_name"]: v["id"] for v in client.get(f"/studio/stations/{pid}").json()["versions"]
    }
    seven, eight = ids["st40-v7.xml"], ids["line3-processes.xml"]
    url = f"/studio/stations/{pid}/compare"

    early = client.get(url, params={"before": seven, "after": eight}).json()
    assert early["verdict"] == "no_parts" and early["past_parts"] is None and early["changes"]
    csv_url, both = f"{url}.csv", {"before": seven, "after": eight}
    assert client.get(csv_url, params=both).status_code == 422

    got = _parts(client, pid)
    assert got.status_code == 201, got.text
    assert (got.json()["parts"], got.json()["values"]) == (4812, ["torque_nm"])
    key = KEY["v7_to_v8"]
    c = client.get(url, params=both).json()
    assert c["title"] == "Version 8 would stop the station for good"
    assert (c["before"]["made"], c["after"]["made"]) == (key["parts"], key["parts_before_stop"])
    assert c["after"]["stopped"]["serial"] == key["stops_at_part"]
    limits = next(x for x in c["changes"] if x["kind"] == "limits")
    assert limits["parts_total"] == len(limits["parts"]) == key["limit_changes"]
    first = limits["parts"][0]
    assert (first["serial"], first["readings"], first["before"], first["after"]) == (
        "0048396", {"Torque": 42.6}, True, False,
    )  # fmt: skip

    up = client.get(url, params={"before": seven, "after": ids["st40-v7-after-upgrade.xml"]}).json()
    assert up["before"]["label"] == "Before" and up["verdict"] == "to_check"

    rows = client.get(csv_url, params=both).text.strip().splitlines()
    assert rows[0] == "serial,time,torque_nm,Version 7,Version 8,same" and len(rows) == 4813
    assert rows[1] == "0048195,2026-11-24T06:00:00+05:30,45.1,pass,pass,yes"
    assert rows[-1].endswith("pass,not made,no")
    gone = client.get(url, params={"before": seven, "after": str(uuid.uuid4())})
    assert gone.status_code == 404


def test_past_parts_rights_and_errors(client: TestClient, owner: psycopg.Connection) -> None:
    a, b = seed_tenant(owner, ("MNS", "PUN")), seed_tenant(owner)
    _sign_in(client, _engineer(owner, a))
    _load(client, a.plants["MNS"], "st40-v7.xml")
    pid = _stations(client)["ST40"]["process_id"]
    vid = client.get(f"/studio/stations/{pid}").json()["version"]["id"]
    bad = _parts(client, pid, b"serial,time,speed\n1,2026-01-01,4")
    assert bad.status_code == 422 and "torque_nm" in bad.json()["error"]["message"]
    assert client.get(f"/studio/stations/{pid}").json()["past_parts"] is None

    # The newest file counts, also when it is an old one loaded again.
    few = b"serial,time,torque_nm\n=1+1,2026-01-01T06:00,44"
    for data, n in ((None, 4812), (few, 1), (None, 4812), (few, 1)):
        assert _parts(client, pid, data).json()["parts"] == n
        assert client.get(f"/studio/stations/{pid}").json()["past_parts"]["parts"] == n
    both = {"before": vid, "after": vid}
    sheet = client.get(f"/studio/stations/{pid}/compare.csv", params=both).text
    assert "\n'=1+1," in sheet.replace("\r", "")

    for email in (_engineer(owner, b), _engineer(owner, a, "PUN")):
        _sign_in(client, email)
        assert _parts(client, pid).status_code == 404
        assert client.get(f"/studio/stations/{pid}/compare", params=both).status_code == 404
        assert client.get(f"/studio/stations/{pid}/compare.csv", params=both).status_code == 404
    _sign_in(client, a.email)
    assert _parts(client, pid).status_code == 403
