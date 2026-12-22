"""Defect Pareto (docs/plans/defect-pareto.md) against the answer key written from the planted
settings (evals/pareto/answer_key.json), never from the app.

Loads weeks 47-50 one at a time as a plant would and checks after each load what is rising; then
the whole Pareto, a file loaded twice counting once, the defect page, rights, the audit trail of
a download, and that another company sees nothing."""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import openpyxl  # type: ignore[import-untyped]
import pytest
import redis
from fastapi.testclient import TestClient

from app.main import create_app
from tests.demo_data import DEMO
from tests.helpers import api_settings, login_id_for, seed_tenant, set_context
from tests.integration.test_capability import PACK, PACK_KEY, _add, _load

ROOT = Path(__file__).resolve().parents[3]
KEY = json.loads((ROOT / "evals" / "pareto" / "answer_key.json").read_text())
FILES = {
    w["file"]: (DEMO / "out" if "week47" in w["file"] else PACK) / w["file"] for w in KEY["weeks"]
}

pytestmark = pytest.mark.skipif(
    not (PACK_KEY.exists() and all(p.exists() for p in FILES.values())),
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


def _parts(bars: list[dict[str, Any]]) -> dict[str | None, int]:
    return {b["code"]: b["parts"] for b in bars}


def test_pareto_matches_the_planted_key(client: TestClient, owner: Any, tmp_path: Path) -> None:
    t = seed_tenant(owner)
    _sign_in(client, t.email)
    assert client.get("/pareto").json()["bars"] == []

    # After each week loaded, what is rising (and whether it can be judged yet).
    for step in KEY["rising_after"]:
        _load(client, t, FILES[step["loaded"][-1]])
        got = client.get("/pareto").json()
        assert got["judged"] == step["judged"], step["loaded"][-1]
        assert sorted(b["code"] for b in got["bars"] if b["rising"]) == step["rising"]
        totals: dict[str, int] = {}
        for f in step["loaded"]:
            w = next(x for x in KEY["weeks"] if x["file"] == f)
            for code, by_station in w["rejects"].items():
                totals[code] = totals.get(code, 0) + sum(by_station.values())
        assert _parts(got["bars"]) == totals, step["loaded"][-1]

    # The whole Pareto: counts, shares, running shares, worst first, and its sentence.
    got = client.get("/pareto").json()
    want = KEY["pareto_all"]
    assert [b["code"] for b in got["bars"]] == [w["defect"] for w in want]
    for b, w in zip(got["bars"], want, strict=True):
        assert b["parts"] == w["parts"] and b["share"] == pytest.approx(w["share"], abs=0.1)
        assert b["running"] == pytest.approx(w["running"], abs=0.1)
    assert got["bars"][0]["name"] == "Crack" and got["bars"][0]["rate"] > 0
    assert got["says"].startswith("3 defects make 90%")
    assert got["first_week"] == "2026-W46" and got["last_week"] == "2026-W50"

    # A re-export of week 48 (same rows, new bytes) changes nothing: one result per part and check.
    again = tmp_path / "line3_mes_week48_again.xlsx"
    book = openpyxl.load_workbook(FILES["line3_mes_week48.xlsx"])
    book.save(again)
    _load(client, t, again)
    assert _parts(client.get("/pareto").json()["bars"]) == _parts(got["bars"])

    # Narrowed to a station; one place at a time; a bad period.
    st30 = client.get("/pareto", params={"station": "ST30"}).json()
    assert _parts(st30["bars"])["DIM-03"] == 45 and "ST30" in st30["choices"]["stations"]
    assert client.get("/pareto", params={"station": "ST30", "line": "L3"}).status_code == 422
    assert client.get("/pareto", params={"weeks": 7}).status_code == 422

    # The defect page: burrs, all 60 at ST30 on BRK-220, week 49 only, the first parts listed.
    d = client.get("/pareto/BUR-04").json()
    assert d["bar"]["parts"] == 60 and d["total"] == 60 and len(d["parts"]) == 10
    assert d["stations"] == [{"name": "ST30", "parts": 60}]
    assert [c["name"] for c in d["part_nos"]] == ["BRK-220"]
    weeks = {w["week"]: w["parts"] for w in d["trend"]}
    assert weeks["2026-W49"] == 60 and sum(weeks.values()) == 60
    assert d["parts"] == sorted(d["parts"], key=lambda p: (p["at"], p["serial_no"]))
    assert len(client.get("/pareto/BUR-04", params={"all": True}).json()["parts"]) == 60
    assert client.get("/pareto/bur-04").json()["total"] == 60  # any case
    assert client.get("/pareto/XYZ-99").status_code == 404

    # Download is recorded.
    csv = client.get("/pareto/download.csv")
    assert csv.status_code == 200 and csv.text.startswith("code,name,parts")
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        n = owner.execute(
            "SELECT count(*) FROM audit_events WHERE action = 'pareto.downloaded'"
        ).fetchone()[0]
    assert n == 1

    # Rights: whoever may view 8D investigations may look; an admin, who has none, may not.
    _sign_in(client, _add(owner, t, "sup", "production_supervisor"))
    assert client.get("/pareto").status_code == 200
    _sign_in(client, _add(owner, t, "adm", "admin"))
    assert client.get("/pareto").status_code == 403

    # Another company sees nothing.
    other = seed_tenant(owner)
    _sign_in(client, other.email)
    assert client.get("/pareto").json()["bars"] == []
    assert client.get("/pareto/BUR-04").status_code == 404
