"""Supplier quality (docs/plans/supplier-quality.md) against Tanvi's supplier answer key
(database/seeds/ncr_pack/supplier_key.py), which reads the plant files, not the app.

Loads weeks 47-50 as a plant would, raises the nut-lot complaint (CC-2026-135) and the die
complaint (CC-2026-118), marks only the first as SUP-N02's, and checks the numbers, the blame
rule, the audit trail, view rights and that another company sees nothing."""

import json
import runpy
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import psycopg
import pytest
import redis
from fastapi.testclient import TestClient

from app.main import create_app
from tests.demo_data import WEEK47_FIXED
from tests.helpers import (
    Seeded,
    api_settings,
    login_digest_for,
    login_id_for,
    seed_tenant,
    set_context,
)

SEEDS = Path(__file__).resolve().parents[3] / "database" / "seeds"
PACK = SEEDS / "ncr_pack" / "out"
KEY = PACK / "answer_key.json"

pytestmark = pytest.mark.skipif(
    not (KEY.exists() and WEEK47_FIXED.exists()),
    reason="NCR pack not generated: see database/seeds/ncr_pack/README.md",
)


@pytest.fixture
def client(r: redis.Redis) -> Iterator[TestClient]:
    with TestClient(create_app(api_settings(storage_backend="memory"))) as c:
        yield c


def _sign_in(client: TestClient, email: str) -> None:
    client.cookies.clear()
    resp = client.post("/auth/sign-in", json={"employee_id": login_id_for(email)})
    assert resp.status_code == 200, resp.text


def _load(client: TestClient, t: Seeded, path: Path) -> None:
    job = client.post(
        "/imports",
        data={"plant_id": str(t.plants["MNS"])},
        files={"file": (path.name, path.read_bytes())},
    )
    assert job.status_code in (200, 201), job.text
    assert client.post(f"/imports/{job.json()['id']}/load").status_code == 200


def _raise(client: TestClient, t: Seeded, case: dict[str, Any]) -> str:
    created = client.post(
        "/ncrs",
        json={
            "plant_id": str(t.plants["MNS"]),
            "title": f"BRK-220 {case['code']} ({case['no']})",
            "customer": "OEM-A",
            "complaint_ref": case["no"],
            "defect_code": case["code"],
            "serials": case["serials"],
            "investigate": True,
        },
    )
    assert created.status_code == 201, created.text
    return str(created.json()["id"])


def _add_supervisor(owner: psycopg.Connection, t: Seeded) -> str:
    email = f"sup@{t.slug}.example"
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        uid = owner.execute(
            "INSERT INTO users (tenant_id, email, display_name, state, login_id_hash, "
            "login_id_hint, login_id_issued_at) "
            "VALUES (%s, %s, 'Supervisor', 'active', %s, %s, now()) RETURNING id",
            (t.tenant_id, email, login_digest_for(email), login_id_for(email)[-4:]),
        ).fetchone()[0]  # type: ignore[index]
        owner.execute(
            "INSERT INTO memberships (tenant_id, user_id, plant_id, roles) "
            "VALUES (%s, %s, %s, ARRAY['production_supervisor'])",
            (t.tenant_id, uid, t.plants["MNS"]),
        )
    return email


def test_supplier_quality_matches_the_answer_key(client: TestClient, owner: Any) -> None:
    want = runpy.run_path(str(SEEDS / "ncr_pack" / "supplier_key.py"))["expected"]()
    key = json.loads(KEY.read_text())
    cases = {c["no"]: c for c in key["complaints"]}
    t = seed_tenant(owner)
    _sign_in(client, t.email)
    for f in [WEEK47_FIXED] + [PACK / w["file"] for w in key["weeks"]]:
        _load(client, t, f)

    nut = _raise(client, t, cases["CC-2026-135"])
    die = _raise(client, t, cases["CC-2026-118"])

    # Nothing is blamed until a person marks it, even with the nut lot in the trace.
    before = {r["supplier"]: r for r in client.get("/suppliers").json()["suppliers"]}
    assert before["SUP-N02"]["ncrs_open"] == 0 and before["SUP-N02"]["ppm"] == 0

    # The suggestion names the nut supplier and the bad lot; the coil supplier is there too.
    hints = {h["supplier"]: h for h in client.get(f"/ncrs/{nut}/suppliers").json()["items"]}
    assert "CL-3129" in hints["SUP-N02"]["lots"]
    assert hints["SUP-N02"]["parts"] == len(cases["CC-2026-135"]["serials"])
    assert "SUP-S01" in hints  # a suggestion only: SUP-S01 is not the cause

    marked = client.put(f"/ncrs/{nut}/supplier", json={"supplier_code": " SUP-N02 "})
    assert marked.status_code == 200, marked.text
    assert marked.json()["supplier_code"] == "SUP-N02"

    got = {r["supplier"]: r for r in client.get("/suppliers").json()["suppliers"]}
    assert set(got) == set(want)
    for sup, w in want.items():
        g = got[sup]
        assert (g["parts_built"], g["lots"], g["parts_reported"]) == (
            w["parts_built"],
            w["lots"],
            w["parts_reported"],
        ), sup
        assert round(g["ppm"]) == w["ppm"], sup
        assert g["ncrs_open"] + g["ncrs_closed"] == len(w["ncrs"]), sup
    first = client.get("/suppliers").json()["suppliers"][0]
    assert first["supplier"] == "SUP-N02"  # worst PPM first

    detail = client.get("/suppliers/SUP-N02").json()
    assert [n["id"] for n in detail["ncrs"]] == [nut]
    assert client.get("/suppliers/SUP-S01").json()["ncrs"] == []
    assert client.get("/suppliers/SUP-X99").status_code == 404
    assert client.get("/suppliers?days=7").status_code == 422

    # Clearing it takes the NCR off again; the die NCR was never anyone's.
    assert client.put(f"/ncrs/{nut}/supplier", json={"supplier_code": ""}).status_code == 200
    assert client.get("/suppliers/SUP-N02").json()["ncrs"] == []
    assert client.get(f"/ncrs/{die}").json()["supplier_code"] is None
    client.put(f"/ncrs/{nut}/supplier", json={"supplier_code": "SUP-N02"})

    csv = client.get("/suppliers/download.csv")
    assert csv.status_code == 200 and csv.text.startswith("supplier,lots,parts_built")
    assert "SUP-N02" in csv.text

    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        actions = [
            r[0]
            for r in owner.execute(
                "SELECT action FROM audit_events WHERE tenant_id = %s "
                "AND action IN ('ncr.supplier_changed', 'supplier_quality.downloaded') "
                "ORDER BY occurred_at",
                (t.tenant_id,),
            )
        ]
    assert actions.count("ncr.supplier_changed") == 3
    assert actions.count("supplier_quality.downloaded") == 1

    # A supervisor has no supplier rights: no list, no marking.
    sup = _add_supervisor(owner, t)
    _sign_in(client, sup)
    assert client.get("/suppliers").status_code == 403
    assert client.put(f"/ncrs/{nut}/supplier", json={"supplier_code": "X"}).status_code == 403

    # Another company sees no suppliers and can't reach this NCR.
    other = seed_tenant(owner)
    _sign_in(client, other.email)
    assert client.get("/suppliers").json()["suppliers"] == []
    assert client.get("/suppliers/SUP-N02").status_code == 404
    assert client.put(f"/ncrs/{nut}/supplier", json={"supplier_code": "X"}).status_code == 404
