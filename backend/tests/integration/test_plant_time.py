"""A plant outside India: the same export gives the same trace, shown in that plant's time."""

import io

import psycopg
import pytest
from docx import Document
from fastapi.testclient import TestClient

from tests.demo_data import WEEK47_FIXED, answer_key, needs_generated
from tests.helpers import seed_tenant
from tests.integration.test_containment import (  # noqa: F401 - fixtures
    _form,
    _load,
    _sign_in,
    client,
)
from tests.integration.test_ncr_flow import _ok


@needs_generated
@pytest.mark.parametrize("zone", ["Europe/Berlin", "America/Chicago"])
def test_a_plant_anywhere_reads_and_shows_its_own_time(
    client: TestClient,  # noqa: F811
    owner: psycopg.Connection,
    zone: str,
) -> None:
    india, away = seed_tenant(owner), seed_tenant(owner, time_zone=zone)
    serials = [r["serial"] for r in answer_key()["returned"]]
    traces = []
    for t in (india, away):
        _sign_in(client, t.email)
        _load(client, t, WEEK47_FIXED)
        ncr = _ok(client.post("/ncrs", json=_form(t, serials)))
        traces.append(client.get(f"/ncrs/{ncr['id']}/trace").json()["suggested"])
    home, abroad = traces
    assert client.get("/auth/me").json()["plants"][0]["time_zone"] == zone
    assert ncr["time_zone"] == zone
    # Same wall clock in the file, so the same parts and words; a different moment in UTC.
    assert abroad["parts"] == home["parts"] == 1246
    assert abroad["candidate"]["label"] == home["candidate"]["label"]
    assert abroad["candidate"]["from_ts"] != home["candidate"]["from_ts"]

    word = client.get(f"/ncrs/{ncr['id']}/report.docx")
    assert word.status_code == 200, word.text
    footer = Document(io.BytesIO(word.content)).sections[0].footer.paragraphs[0].text
    assert footer.endswith(f"times in {zone}")
