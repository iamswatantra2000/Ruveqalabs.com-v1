"""NCR test pack (database/seeds/ncr_pack), known answers over HTTP: load weeks 47-50 the way a
plant would, raise an NCR per customer complaint and check the suggested suspect range against
Tanvi's answer key. Proves the files import clean and that the trace finds each planted cause:
a tool (die T-42), a worn tool (blank die B-07) and a supplier lot (clinch nuts CL-3129)."""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import redis
from fastapi.testclient import TestClient

from app.main import create_app
from tests.demo_data import WEEK47_FIXED
from tests.helpers import Seeded, api_settings, login_id_for, seed_tenant

PACK = Path(__file__).resolve().parents[3] / "database" / "seeds" / "ncr_pack" / "out"
KEY = PACK / "answer_key.json"

pytestmark = pytest.mark.skipif(
    not (KEY.exists() and WEEK47_FIXED.exists()),
    reason="NCR pack not generated: cd backend && uv run --group seed python "
    "../database/seeds/demo_brk220/generate.py && uv run --group seed python "
    "../database/seeds/ncr_pack/generate.py",
)


@pytest.fixture
def client(r: redis.Redis) -> Iterator[TestClient]:
    with TestClient(create_app(api_settings(storage_backend="memory"))) as c:
        yield c


def _load(client: TestClient, t: Seeded, path: Path) -> dict[str, Any]:
    job = client.post(
        "/imports",
        data={"plant_id": str(t.plants["MNS"])},
        files={"file": (path.name, path.read_bytes())},
    )
    assert job.status_code in (200, 201), job.text
    body: dict[str, Any] = job.json()
    assert client.post(f"/imports/{body['id']}/load").status_code == 200
    return body


def test_ncr_pack_complaints_trace_to_their_planted_causes(client: TestClient, owner: Any) -> None:
    key = json.loads(KEY.read_text())
    t = seed_tenant(owner)
    client.cookies.clear()
    resp = client.post("/auth/sign-in", json={"employee_id": login_id_for(t.email)})
    assert resp.status_code == 200, resp.text

    for f in [WEEK47_FIXED] + [PACK / w["file"] for w in key["weeks"]]:
        _load(client, t, f)

    plant = str(t.plants["MNS"])
    cases = {c["no"]: c for c in key["complaints"]}

    # CC-2026-136: one good serial, one with a digit missing, one not made yet -> blocked.
    bad = cases["CC-2026-136"]["serials"]
    check = client.post("/ncrs/serial-check", json={"plant_id": plant, "serials": bad}).json()
    assert check["found"] == [bad[0]] and sorted(check["unknown"]) == sorted(bad[1:])

    # CC-2026-129: messy serials (case, spaces) are cleaned and all found.
    messy = cases["CC-2026-129"]["serials"]
    check = client.post("/ncrs/serial-check", json={"plant_id": plant, "serials": messy}).json()
    assert len(check["found"]) == 4 and check["unknown"] == []

    for no, want_id, want_value in (
        ("CC-2026-118", "tool:ST20", "T-42"),
        ("CC-2026-133", "tool:ST10", "B-07"),
        ("CC-2026-135", "lot:NUT", "CL-3129"),
    ):
        c = cases[no]
        e = c["expected"]
        created = client.post(
            "/ncrs",
            json={
                "plant_id": plant,
                "title": f"BRK-220 {c['code']} ({no})",
                "customer": "OEM-A",
                "complaint_ref": no,
                "defect_code": c["code"],
                "serials": c["serials"],
                "investigate": True,
            },
        )
        assert created.status_code == 201, created.text
        ncr = created.json()
        s = client.get(f"/ncrs/{ncr['id']}/trace").json()["suggested"]
        cand = s["candidate"]
        assert (cand["id"], cand["value"]) == (want_id, want_value), (no, cand)
        assert (cand["first_serial"], cand["last_serial"], s["parts"]) == (
            e["first_serial"],
            e["last_serial"],
            e["parts"],
        ), no
        assert s["out_of_limit"] == e["out_of_limit"], no
        assert s["caught_in_house"] == e["caught_in_house"], no
        assert s["locations"] == e["locations"], no
        assert s["returned"] == len(c["serials"]), no
