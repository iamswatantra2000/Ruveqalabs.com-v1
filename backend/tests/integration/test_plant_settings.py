"""A brand-new plant (ADR-015): only its time zone is set. Its own export loads, its names are
explained once, and from then on the app uses its words."""

import io
from typing import Any

import openpyxl  # type: ignore[import-untyped]
import psycopg
import pytest
from fastapi.testclient import TestClient

from tests.demo_data import BROKEN
from tests.helpers import Seeded, seed_tenant, set_context
from tests.integration.test_containment import (  # noqa: F401 - fixtures
    _add_user,
    _sign_in,
    client,
)
from tests.integration.test_ncr_flow import _ok


def _export() -> bytes:
    """The small demo file in another plant's words: serials, part, staff IDs, places, defects."""
    wb = openpyxl.load_workbook(BROKEN / "mini_clean.xlsx")
    for ws in wb:
        for row in ws.iter_rows(min_row=2):
            for c in row:
                if isinstance(c.value, str):
                    v = c.value.replace("BRK220-L3-", "HSG40-").replace("BRK-220", "HSG-40")
                    c.value = v.replace("OP", "E102") if v.startswith("OP") else v
    for i, row in enumerate(wb["Serials"].iter_rows(min_row=2)):
        row[9].value = ("WH-2", "CUSTOMER", "RJ-BIN")[i % 3]
    for r, code in ((2, "SN-03"), (3, "SN-03"), (4, "cracked"), (5, "CRK-9")):
        wb["QC"].cell(r, 3).value = code
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


@pytest.fixture
def new(owner: psycopg.Connection) -> Seeded:
    return seed_tenant(owner, demo_settings=False)


@pytest.fixture
def base(new: Seeded) -> str:
    return f"/plants/{new.plants['MNS']}"


@pytest.fixture
def admin(new: Seeded, owner: psycopg.Connection) -> str:
    return _add_user(owner, new, "admin", "E10001")


def _load(client: TestClient, t: Seeded) -> dict[str, Any]:  # noqa: F811
    job = _ok(
        client.post(
            "/imports",
            data={"plant_id": str(t.plants["MNS"])},
            files={"file": ("export.xlsx", _export())},
        )
    )
    assert job["status"] == "ready", client.get(f"/imports/{job['id']}").json()["issues"][:5]
    return _ok(client.post(f"/imports/{job['id']}/load"))


def _code(r: Any) -> tuple[int, str]:
    return r.status_code, r.json()["error"]["code"]


def test_a_new_plant_in_its_own_words(
    client: TestClient,  # noqa: F811
    new: Seeded,
    base: str,
    admin: str,
) -> None:
    _sign_in(client, admin)
    empty = _ok(client.get(f"{base}/settings"))
    assert not empty["time_zone_locked"] and empty["locations"] == empty["defects"] == []
    _ok(client.put(f"{base}/settings/time-zone", json={"time_zone": "Europe/Berlin"}))

    _load(client, new)
    assert _ok(client.get(f"{base}/new-names")) == {"locations": 3, "defects": 3}
    fit = client.get(f"{base}/serial-fit", params={"example": "hsg40-0000001"}).json()
    assert fit == {"fits": 100, "total": 100}
    assert client.get(f"{base}/serial-fit", params={"example": "HSG41-1"}).json()["fits"] == 0
    # Nothing is explained yet: every part counts as stock, and no limits is not "0 outside".
    serials = ["HSG40-0039218", "HSG40-0039219", "HSG40-0039220"]
    form = {
        "plant_id": str(new.plants["MNS"]),
        "title": "Sink marks",
        "customer": "OEM-A",
        "defect_code": "SN-03",
        "serials": serials,
        "investigate": True,
    }
    ncr = _ok(client.post("/ncrs", json=form))
    assert ncr["defect_name"] is None
    _sign_in(client, new.email)
    rng = client.get(f"/ncrs/{ncr['id']}/trace").json()["suggested"]
    assert rng["places"] == {} and rng["limits_set"] is False
    assert rng["caught_in_house"] == 2

    _sign_in(client, admin)
    body = {"items": [{"name": "customer", "meaning": "customer"}]}
    _ok(client.put(f"{base}/settings/locations", json=body))
    body = {"items": [{"name": "RJ-BIN", "meaning": "scrapped"}]}
    got = _ok(client.put(f"{base}/settings/locations", json=body))
    assert [(x["name"], x["meaning"]) for x in got["locations"]][0] == ("WH-2", None)
    body = {"items": [{"code": "CRK-9", "name": "Crack"}, {"code": "SN-03", "name": "Sink mark"}]}
    _ok(client.put(f"{base}/settings/defects", json=body))
    # "CRACKED" named "Crack" is CRK-9 written differently.
    body = {"items": [{"code": "CRACKED", "name": "crack"}]}
    got = _ok(client.put(f"{base}/settings/defects", json=body))
    assert {(x["code"], x["name"], x["parts"]) for x in got["defects"]} == {
        ("CRK-9", "Crack", 2),
        ("SN-03", "Sink mark", 2),
    }
    assert {(m["station"], m["unit"]) for m in got["measured"]} >= {("ST20", "kN")}
    limit = {"part_no": "HSG-40", "station": "ST20", "parameter": "Press force", "high": 100}
    _ok(client.put(f"{base}/settings/limits", json={"items": [limit | {"unit": "N"}]}))

    _sign_in(client, new.email)
    url = f"/ncrs/{ncr['id']}"
    assert client.get(url).json()["defect_name"] == "Sink mark"
    rng = client.get(f"{url}/trace").json()["suggested"]
    assert rng["places"] == {"CUSTOMER": "customer", "RJ-BIN": "scrapped"}
    assert rng["limits_set"] is False  # newtons never judge kilonewtons

    _sign_in(client, admin)
    row = _ok(client.get(f"{base}/settings"))["limits"][0]
    _ok(client.put(f"{base}/settings/limits", json={"items": [row | {"unit": "kN"}]}))
    _sign_in(client, new.email)
    rng = client.get(f"{url}/trace").json()["suggested"]
    assert rng["limits_set"] and rng["out_of_limit"] == rng["parts"]
    assert rng["limits"][0]["side"] == "above" and rng["limits"][0]["lim"] == 100

    done = _ok(client.post(f"{url}/containment", json={"pick": rng["candidate"]["id"]}))
    tasks = {t["location"]: t["title"] for t in done["tasks"]}
    assert tasks == {
        "WH-2": "Sort HSG-40 in WH-2",
        "CUSTOMER": "Ask OEM-A to hold the suspect HSG-40",
    }


def test_the_time_zone_locks_with_the_first_data(
    client: TestClient,  # noqa: F811
    new: Seeded,
    base: str,
    admin: str,
) -> None:
    _sign_in(client, admin)
    url = f"{base}/settings/time-zone"
    assert _code(client.put(url, json={"time_zone": "Mars/Base"})) == (422, "unknown_time_zone")
    job = _load(client, new)
    assert _ok(client.get(f"{base}/settings"))["time_zone_locked"] is True
    assert _code(client.put(url, json={"time_zone": "Asia/Tokyo"})) == (409, "time_zone_locked")
    _ok(client.post(f"/imports/{job['id']}/rollback"))
    assert _ok(client.put(url, json={"time_zone": "Asia/Tokyo"}))["time_zone"] == "Asia/Tokyo"


def test_only_a_plant_admin_changes_settings_and_every_change_is_recorded(
    client: TestClient,  # noqa: F811
    owner: psycopg.Connection,
    new: Seeded,
    base: str,
    admin: str,
) -> None:
    head = _add_user(owner, new, "quality_head", "E10002")
    ids = {"serial_example": "hsg40-0047815", "staff_id_example": "E10234"}
    _sign_in(client, new.email)  # a quality engineer
    assert client.get(f"{base}/settings").status_code == 403
    assert client.put(f"{base}/settings/ids", json=ids).status_code == 403
    _sign_in(client, head)
    assert client.get(f"{base}/settings").status_code == 200
    assert client.put(f"{base}/settings/ids", json=ids).status_code == 403
    _sign_in(client, admin)
    other = seed_tenant(owner)
    assert client.get(f"/plants/{other.plants['MNS']}/settings").status_code == 403
    assert _ok(client.put(f"{base}/settings/ids", json=ids))["serial_example"] == "HSG40-0047815"
    _ok(client.put(f"{base}/settings/ids", json=ids))  # nothing changed: nothing recorded
    limit = {"part_no": "P", "station": "S", "parameter": "Temp", "low": 5, "high": 1}
    url = f"{base}/settings/limits"
    assert _code(client.put(url, json={"items": [limit]})) == (422, "low_over_high")
    twice = [limit | {"high": 9}, limit | {"high": 9, "parameter": "TEMP"}]
    assert _code(client.put(url, json={"items": twice})) == (422, "listed_twice")
    saved = _ok(client.put(url, json={"items": twice[:1]}))["limits"]
    assert _ok(client.put(url, json={"removed": [saved[0]["id"]]}))["limits"] == []
    with owner.transaction():
        set_context(owner, new.tenant_id, new.plant_ids)
        rows = owner.execute(
            "SELECT action, data FROM audit_events WHERE action LIKE 'plant.%' ORDER BY occurred_at"
        ).fetchall()
    assert [r[0] for r in rows] == ["plant.ids_set", "plant.limits_set", "plant.limits_set"]
    assert rows[0][1]["changes"][1] == {"what": "staff_id", "before": None, "after": "E10234"}
