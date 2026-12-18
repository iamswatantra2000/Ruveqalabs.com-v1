"""A plant that only tracks lots (database/seeds/demo_hsg40) takes a complaint to a closed 8D, and
every number matches the answer key its generator worked out."""

import importlib.util
import io
import json
from pathlib import Path

import psycopg
import pytest
from docx import Document
from fastapi.testclient import TestClient

from tests.helpers import Seeded
from tests.integration.test_containment import _add_user, _sign_in
from tests.integration.test_import_columns import plant  # noqa: F401 - fixture
from tests.integration.test_imports import a, b, client  # noqa: F401 - fixtures
from tests.integration.test_lots_and_machines import SAID, _load, _raise
from tests.integration.test_ncr_flow import _ai, _ok

DEMO = Path(__file__).resolve().parents[3] / "database" / "seeds" / "demo_hsg40"
KEY = json.loads((DEMO / "answer_key.json").read_text())


def test_the_committed_files_are_what_the_generator_writes() -> None:
    spec = importlib.util.spec_from_file_location("demo_hsg40", DEMO / "generate.py")
    assert spec and spec.loader
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    for name, text in made.build().items():
        assert (DEMO / name).read_text() == text, name


def test_a_lot_only_plant_reaches_a_closed_8d(
    client: TestClient,  # noqa: F811
    plant: Seeded,  # noqa: F811
    owner: psycopg.Connection,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _ai(monkeypatch, "fake")
    head = _add_user(owner, plant, "quality_head", "QH01")
    supervisor = _add_user(owner, plant, "production_supervisor", "SV04")
    said = SAID | {
        "MT_ACT": ("measurement", "Melt temperature", "°C"),
        "RSN": ("defect",) + (None,) * 2,
    }
    job = _load(client, plant, (DEMO / "lots.csv").read_text(), "lots.csv", **said)
    assert job["match"]["lots"] == KEY["plant"]["lots"]
    assert job["match"]["pieces"] == KEY["plant"]["pieces"]
    changes = (DEMO / "mould_changes.csv").read_text()
    _load(client, plant, changes, "mould_changes.csv", By=("operator", None, None))

    url = _raise(client, plant, serials=KEY["returned"], defect_code="SN-03", customer="OEM-B")
    rng = client.get(f"{url}/trace").json()["suggested"]
    want = KEY["range"]
    assert rng["candidate"]["key"] == want["machine"]
    assert rng["candidate"]["started_by"]["tool_in"] == want["tool_in"]
    assert rng["parts"] == want["pieces"] and rng["locations"] == want["locations"]
    assert sorted({u["number"] for u in rng["units"]}) == want["lots"]
    assert rng["caught_in_house"] == want["rejected_in_house"]
    contained = _ok(client.post(f"{url}/containment", json={}))

    found = _ok(client.post(f"{url}/findings"))["findings"]
    assert not found["counts"]["too_few"] and found["counts"]["unit"] == "lot"
    assert found["factors"][0]["label"] == KEY["cause"], [f["label"] for f in found["factors"]]
    assert KEY["not_a_cause"] not in " ".join(f["label"] for f in found["factors"])
    for i, f in enumerate(found["factors"]):
        say = {"decision": "confirmed" if i == 0 else "dismissed"}
        _ok(client.post(f"{url}/findings/{f['id']}/decision", json=say))
    d3 = _ok(client.post(f"{url}/causes/confirm"))["report"]["D3"]["text"]
    assert f"{want['pieces']:,} pieces in {len(want['lots'])} lots" in d3

    for d in ("D2", "D4"):
        _ok(client.post(f"{url}/report/{d}/draft"))
        _ok(client.put(f"{url}/report/{d}", json={"accept": True}))
    for d in ("D1", "D7", "D8"):
        _ok(client.put(f"{url}/report/{d}", json={"text": f"{d} by hand."}))
    action = {"kind": "corrective", "title": "Repair M-14", "owner": "Toolroom"}
    action |= {"due_on": "2026-12-20", "check": "First 500 pieces"}
    act = _ok(client.post(f"{url}/actions", json=action))["actions"][0]["id"]
    _ok(client.post(f"{url}/submit"))
    _sign_in(client, head)
    _ok(client.post(f"{url}/review", json={"approve": True}))
    _ok(client.post(f"{url}/actions/{act}/done", json={"evidence": "500 of 500 clean"}))
    _sign_in(client, supervisor)
    (floor,) = client.get("/floor/tasks").json()["items"]
    assert floor["numbers"] == want["lots"]
    for t in contained["tasks"]:
        _ok(client.post(f"/containment-tasks/{t['id']}/done", json={}))
    _sign_in(client, head)
    assert _ok(client.post(f"{url}/close"))["status"] == "closed"

    assert client.get(f"{url}/report.pdf").content.startswith(b"%PDF")
    doc = Document(io.BytesIO(client.get(f"{url}/report.docx").content))
    text = "\n".join(c.text for t in doc.tables for row in t.rows for c in row.cells)
    assert "Lots returned" in text and "pieces in" in text
