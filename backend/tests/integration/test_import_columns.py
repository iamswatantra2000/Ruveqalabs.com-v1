"""Step 5 over HTTP: an unseen file is matched, read back and loaded; the next one loads by itself.
A wide CSV alone carries a complaint through containment, with the plant's own measurement."""

import uuid
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient

from tests.helpers import Seeded, set_context
from tests.integration.test_imports import (  # noqa: F401 - fixtures
    MES_TABLES,
    _as,
    _rows,
    a,
    b,
    client,
)

HEAD = "Part ID,Product,Finished,Machine,Mould,Batch,MT_ACT,Judgement,RSN"


def _week(first: int, n: int = 60, head: str = HEAD, extra: str = "") -> str:
    rows = [head]
    for i in range(n):
        bad = i % 20 == 19
        rows.append(
            f"HSG40-{first + i:07d},HSG-40,2026-11-21 {6 + i // 60:02d}:{i % 60:02d},IM-1,M-12,"
            f"PP-{5521 + i // 30},{243 + (9 if bad else i % 3)}.5,{'NG' if bad else 'OK'},"
            f"{'SN-03' if bad else ''}{extra}"
        )
    return "\n".join(rows) + "\n"


def _up(c: TestClient, t: Seeded, text: str, name: str = "im1_week_47.csv") -> dict[str, Any]:
    r = c.post(
        "/imports", data={"plant_id": str(t.plants["MNS"])}, files={"file": (name, text.encode())}
    )
    assert r.status_code == 201, r.text
    body: dict[str, Any] = c.get(f"/imports/{r.json()['id']}").json()
    return body


def _say(job: dict[str, Any], **said: Any) -> dict[str, Any]:
    sheets = []
    for s in job["match"]["sheets"]:
        cols = []
        for c in s["columns"]:
            field, name, unit = said.get(c["header"], (c["field"], c["name"], c["unit"]))
            cols.append({"key": c["key"], "field": field, "name": name, "unit": unit})
        sheets.append({"name": s["name"], "skip": False, "columns": cols})
    return {"sheets": sheets}


ANSWERS = {
    "MT_ACT": ("measurement", "Melt temperature", "°C"),
    "RSN": ("defect", None, None),
}


@pytest.fixture
def plant(client: TestClient, a: Seeded, owner: psycopg.Connection) -> Seeded:  # noqa: F811
    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        owner.execute("UPDATE plants SET serial_example = NULL")
    _as(client, a)
    return a


def test_match_once_then_files_load_by_themselves(
    client: TestClient,  # noqa: F811
    plant: Seeded,
    owner: psycopg.Connection,
) -> None:
    job = _up(client, plant, _week(47815))
    at = f"/imports/{job['id']}"
    assert job["status"] == "needs_match" and job["summary"]["rows_checked"] == 0
    assert client.post(f"{at}/load").json()["error"]["code"] == "import_needs_match"

    r = client.post(f"{at}/columns", json=_say(job, **ANSWERS))
    assert r.status_code == 200, r.text
    ready = r.json()
    assert ready["status"] == "ready" and ready["match"]["parts"] == 60
    assert ready["match"]["layout_name"] == "IM-1 export" and not ready["match"]["confirmed"]
    facts = {f["label"]: f for f in ready["match"]["preview"][0]["rows"][0]["facts"]}
    assert facts["Melt temperature"]["value"] == "243.5 °C"
    assert facts["Time"]["at"].startswith("2026-11-21T00:30")  # 06:00 in India

    # A wrong match is changed before loading, in the same layout.
    fixed = {**ANSWERS, "MT_ACT": ("measurement", "Melt temp", "°C")}
    assert client.post(f"{at}/columns", json=_say(ready, **fixed)).status_code == 200
    loaded = client.post(f"{at}/load").json()
    assert loaded["loaded_counts"] == {
        "production_events": 120, "process_parameters": 60, "material_consumption": 60,
        "quality_results": 60, "equipment_events": 0,
    }  # fmt: skip
    assert client.post(f"{at}/columns", json=_say(ready, **ANSWERS)).status_code == 409
    assert client.patch(f"{at}/layout", json={"name": " Moulding 1 "}).status_code == 200
    assert client.patch(f"{at}/layout", json={"name": "  "}).status_code == 422

    # Next week's file: no question, ready at once, known layout.
    nxt = _up(client, plant, _week(48815), "im1_week_48.csv")
    assert nxt["status"] == "ready" and nxt["match"]["confirmed"]
    assert nxt["template"] == "Moulding 1"
    assert client.post(f"/imports/{nxt['id']}/load").status_code == 200

    # A new column: only that one is asked.
    more = _up(client, plant, _week(49815, head=HEAD + ",HLD_P", extra=",62"), "im1_week_49.csv")
    asked = [c["header"] for c in more["match"]["sheets"][0]["columns"] if c["asked"]]
    assert more["status"] == "needs_match" and asked == ["HLD_P"]

    with owner.transaction():
        set_context(owner, plant.tenant_id, plant.plant_ids)
        n = owner.execute("SELECT count(*) FROM import_layouts").fetchone()
        seen = owner.execute("SELECT DISTINCT parameter, unit FROM process_parameters").fetchall()
        acts = owner.execute(
            "SELECT action FROM audit_events WHERE action LIKE 'import.%'"
        ).fetchall()
    assert n == (1,) and seen == [("Melt temp", "°C")]
    assert {"import.columns_matched", "import.layout_renamed"} <= {x[0] for x in acts}


def test_a_complaint_is_traced_in_an_unseen_file(
    client: TestClient,  # noqa: F811
    plant: Seeded,
) -> None:
    job = _up(client, plant, _week(47815))
    client.post(f"/imports/{job['id']}/columns", json=_say(job, **ANSWERS))
    assert client.post(f"/imports/{job['id']}/load").status_code == 200
    names = client.get(f"/plants/{plant.plants['MNS']}/new-names").json()
    assert names["defects"] == 1
    found = client.post(
        "/ncrs/serial-check",
        json={"plant_id": str(plant.plants["MNS"]), "serials": ["HSG40-0047834", "HSG40-0047854"]},
    )
    assert found.status_code == 200, found.text


def test_layouts_stay_with_their_plant_and_tenant(
    client: TestClient,  # noqa: F811
    plant: Seeded,
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    job = _up(client, plant, _week(47815))
    client.post(f"/imports/{job['id']}/columns", json=_say(job, **ANSWERS))
    _as(client, b)
    assert (
        client.post(f"/imports/{job['id']}/columns", json=_say(job, **ANSWERS)).status_code == 404
    )
    assert client.patch(f"/imports/{job['id']}/layout", json={"name": "x"}).status_code == 404
    assert _up(client, b, _week(47815))["status"] == "needs_match"
    assert all(_rows(owner, b, t) == 0 for t in MES_TABLES)


def test_a_small_layout_never_wins_over_the_exact_one(
    client: TestClient,  # noqa: F811
    plant: Seeded,
) -> None:
    wide = _up(client, plant, _week(47815))
    wide = client.post(f"/imports/{wide['id']}/columns", json=_say(wide, **ANSWERS)).json()
    # Four of the wide file's nine columns, matched later, so it is the newest layout.
    small = _up(
        client,
        plant,
        "Part ID,Product,Finished,Machine\nHSG41-1,HSG-41,2026-11-21 06:00,IM-1\n",
        "small.csv",
    )
    small = client.post(f"/imports/{small['id']}/columns", json=_say(small)).json()
    assert small["match"]["layout_id"] != wide["match"]["layout_id"]
    assert [wide["match"]["layout_name"], small["match"]["layout_name"]] == [
        "IM-1 export",
        "IM-1 export 2",
    ]
    nxt = _up(client, plant, _week(48815), "week_48.csv")
    assert nxt["match"]["layout_id"] == wide["match"]["layout_id"]
    assert nxt["status"] == "ready"


def test_bad_answers_are_refused(client: TestClient, plant: Seeded) -> None:  # noqa: F811
    job = _up(client, plant, _week(47815))
    at = f"/imports/{job['id']}/columns"
    body = _say(job, **ANSWERS, **{"Part ID": ("ignore", None, None)})
    r = client.post(at, json=body)
    assert r.status_code == 422 and "serial number" in r.json()["error"]["message"]
    assert client.post(at, json={"sheets": []}).status_code == 422
    assert client.post(f"/imports/{uuid.uuid4()}/columns", json=body).status_code == 404
    assert client.post(f"/imports/{job['id']}/rollback").json()["status"] == "discarded"
