"""Process capability (docs/plans/process-capability.md) against the answer key written from the
planted settings (evals/capability/answer_key.json), never from the app.

Loads weeks 47-50 as a plant would and checks: each key row within its tolerance, each tool its
own row, ST10's week-49 dip (blank die B-07 refitted without regrind, ncr_pack), the detail page,
view rights, the audit trail of a download, and that another company sees nothing."""

import json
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

ROOT = Path(__file__).resolve().parents[3]
PACK = ROOT / "database" / "seeds" / "ncr_pack" / "out"
PACK_KEY = PACK / "answer_key.json"
KEY = json.loads((ROOT / "evals" / "capability" / "answer_key.json").read_text())

pytestmark = pytest.mark.skipif(
    not (PACK_KEY.exists() and WEEK47_FIXED.exists()),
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


def _add(owner: psycopg.Connection, t: Seeded, who: str, role: str) -> str:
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
            (t.tenant_id, uid, t.plants["MNS"], [role]),
        )
    return email


def _by(rows: list[dict[str, Any]]) -> dict[tuple[str, str | None], dict[str, Any]]:
    return {(r["station"], r["tool"]): r for r in rows}


def test_capability_matches_the_planted_key(client: TestClient, owner: Any) -> None:
    t = seed_tenant(owner)
    _sign_in(client, t.email)
    for f in [WEEK47_FIXED] + [PACK / w["file"] for w in json.loads(PACK_KEY.read_text())["weeks"]]:
        _load(client, t, f)

    rows = client.get("/capability").json()["rows"]
    got = _by(rows)
    tol, key = KEY["tolerance"], {r["row"]: r for r in KEY["rows"]}
    # Each key row against the row that holds the same tool and nothing planted on top of it.
    pairs = {
        "ST20 on T-41": ("ST20", "T-41"),
        "ST20 on T-42 (after regrind, week 47 window)": ("ST20", "T-42"),
        "ST10": ("ST10", "B-08"),  # B-07 carries week 49's die without its regrind
        "ST30": ("ST30", "P-3"),
        "ST40": ("ST40", "M-1"),
    }
    for name, at in pairs.items():
        want, g = key[name], got[at]
        assert g["cpk"] == pytest.approx(want["cpk"], abs=tol), name
        assert g["cp"] == pytest.approx(want["cp"], abs=tol), name
        if want["colour_checked"]:
            assert g["level"] == want["colour"], name

    # Each tool is its own row, worst first; blurred, ST20 would hide T-41 being fine.
    assert rows[0]["station"] == "ST20" and rows[0]["tool"] == "T-42"
    assert got[("ST20", "T-41")]["level"] == "fair" and got[("ST20", "T-42")]["level"] == "poor"
    assert got[("ST20", "T-42")]["why"] == "off_centre" and got[("ST20", "T-42")]["near"] == "upper"

    # ST10 on B-07: its week 49 (refitted without the regrind) dips red in the weekly trend.
    b07 = client.get(f"/capability/{got[('ST10', 'B-07')]['id']}").json()
    weeks = {w["week"]: w["cpk"] for w in b07["trend"]}
    assert weeks["2026-W49"] < 1.0 < min(v for k, v in weeks.items() if k != "2026-W49")

    # The detail page: the change, bins that never straddle a limit, parts outside counted.
    d = client.get(f"/capability/{got[('ST20', 'T-42')]['id']}").json()
    assert d["change"]["before"] == "T-41" and d["change"]["after"] == "T-42"
    assert d["change"]["before_cpk"] == pytest.approx(1.41, abs=tol)
    assert not any(b["start"] < 195 < b["end"] or b["start"] < 160 < b["end"] for b in d["bins"])
    assert sum(b["parts"] for b in d["bins"]) == d["row"]["parts"]
    assert d["outside"] == sum(b["parts"] for b in d["bins"] if b["start"] >= 195)
    assert 450 < d["outside"] < 600  # planted: 529 above the limit in the suspect window
    assert "Centred, it would reach" in d["row"]["says"]

    # A period: the last 4 weeks leave out the oldest days.
    four = client.get("/capability", params={"weeks": 4}).json()["rows"]
    assert all(r["first_at"] >= "2026-11-14" for r in four)
    assert client.get("/capability", params={"weeks": 7}).status_code == 422
    assert client.get("/capability/not-a-key").status_code == 404

    # Download is recorded.
    csv = client.get("/capability/download.csv")
    assert csv.status_code == 200 and csv.text.startswith("plant_code,line,station")
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        n = owner.execute(
            "SELECT count(*) FROM audit_events WHERE action = 'capability.downloaded'"
        ).fetchone()[0]
    assert n == 1

    # Rights: a supervisor may look; a supplier quality engineer has no SPC access.
    _sign_in(client, _add(owner, t, "sup", "production_supervisor"))
    assert client.get("/capability").status_code == 200
    _sign_in(client, _add(owner, t, "sqe", "supplier_quality_engineer"))
    assert client.get("/capability").status_code == 403

    # Another company sees nothing, not even with this plant's row id.
    other = seed_tenant(owner)
    _sign_in(client, other.email)
    assert client.get("/capability").json()["rows"] == []
    assert client.get(f"/capability/{got[('ST20', 'T-42')]['id']}").status_code == 404
