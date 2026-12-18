"""Step 6 over HTTP: a plant that tracks lots gets the right suspect pieces, two machines at one
station are kept apart, and a run most returned parts share is shown with the ones that don't.

`MOULDING` is the worked example of ADR-014: every number below is checked against it by hand."""

from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient

from tests.helpers import Seeded
from tests.integration.test_import_columns import _say, _up, plant  # noqa: F401 - fixtures
from tests.integration.test_imports import a, b, client  # noqa: F401 - fixtures

# Two machines side by side. IM-1's mould was changed at 09:30, in the middle of M-103.
# M-102 ended before it; M-104 ran on IM-2, whose mould was not touched.
LOTS = """Lot No,Product,Started,Finished,Operation,Machine,Mould,Granulate,Qty,Location
M-101,HSG-40,2026-11-20 22:00,2026-11-21 02:00,Moulding,IM-1,M-12,PP-1,5000,WH-A
M-102,HSG-40,2026-11-21 02:00,2026-11-21 07:00,Moulding,IM-2,M-13,PP-1,5000,WH-A
M-103,HSG-40,2026-11-21 06:00,2026-11-21 11:00,Moulding,IM-1,M-12,PP-2,2000,WH-A
M-103,HSG-40,2026-11-21 06:00,2026-11-21 11:00,Moulding,IM-1,M-12,PP-2,3000,CUST
M-104,HSG-40,2026-11-21 07:00,2026-11-21 12:00,Moulding,IM-2,M-13,PP-2,5000,WH-A
M-105,HSG-40,2026-11-21 11:00,2026-11-21 15:00,Moulding,IM-1,M-14,PP-2,5000,WH-A
"""
TOOLS = """When,Operation,Machine,Old mould,New mould,By
2026-11-20 06:00,Moulding,IM-1,M-11,M-12,TL1
2026-11-20 06:00,Moulding,IM-2,M-09,M-13,TL1
2026-11-21 09:30,Moulding,IM-1,M-12,M-14,TL2
"""
SAID = {
    "Started": ("time_start", None, None),
    "Finished": ("time", None, None),
    "Granulate": ("lot", "Granulate", None),
}


def _load(c: TestClient, t: Seeded, text: str, name: str, **said: Any) -> dict[str, Any]:
    job = _up(c, t, text, name)
    if job["status"] == "needs_match":
        r = c.post(f"/imports/{job['id']}/columns", json=_say(job, **said))
        assert r.status_code == 200, r.text
        job = r.json()
    assert job["status"] == "ready", job["issues"]
    r = c.post(f"/imports/{job['id']}/load")
    assert r.status_code == 200, r.text
    return job


def _raise(c: TestClient, t: Seeded, **kw: Any) -> str:
    body = {"plant_id": str(t.plants["MNS"]), "title": "Short shots", "investigate": True}
    r = c.post("/ncrs", json=body | kw)
    assert r.status_code == 201, r.text
    return f"/ncrs/{r.json()['id']}"


@pytest.fixture
def moulding(client: TestClient, plant: Seeded) -> Seeded:  # noqa: F811
    job = _load(client, plant, LOTS, "lots.csv", **SAID)
    assert (job["match"]["lots"], job["match"]["pieces"], job["match"]["parts"]) == (5, 25000, 0)
    job = _load(client, plant, TOOLS, "mould_changes.csv", By=("operator", None, None))
    assert job["match"]["changes"] == 3 and job["match"]["parts"] == 0
    return plant


def test_a_lot_in_progress_at_the_tool_change_is_blocked_whole(
    client: TestClient,  # noqa: F811
    moulding: Seeded,
) -> None:
    # The same lots exported again must not be counted twice.
    again = _up(client, moulding, LOTS.replace("M-101,", "M-100,"), "lots_again.csv")
    assert client.post(f"/imports/{again['id']}/load").status_code == 200
    url = _raise(client, moulding, lots=[{"number": "m-105", "pieces": 12}])
    detail = client.get(url).json()
    assert detail["unit_kind"] == "lot" and detail["by_hand"] is False
    assert detail["units"] == [{"number": "M-105", "pieces": 12}] and detail["returned"] == 12

    trace = client.get(f"{url}/trace").json()
    tool = trace["suggested"]
    assert tool["candidate"]["id"] == "tool:IM-1" and tool["unit_kind"] == "lot"
    assert tool["candidate"]["started_by"]["tool_in"] == "M-14"
    assert tool["candidate"]["made_from"] == "2026-11-21T00:30:00Z"  # M-103 began at 06:00 there
    assert tool["parts"] == tool["candidate"]["parts"] == 10_000
    assert tool["locations"] == {"WH-A": 7_000, "CUST": 3_000}
    assert {u["number"] for u in tool["units"]} == {"M-103", "M-105"}

    # By hand over the same time, the other machine's lot is in as well: it ran then too.
    r = client.post(
        f"{url}/range-check",
        json={"from_ts": "2026-11-21T10:00:00+05:30", "to_ts": "2026-11-21T15:00:00+05:30"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["parts"] == 15_000

    done = client.post(f"{url}/containment", json={"pick": "tool:IM-1"})
    assert done.status_code == 200, done.text
    d = done.json()
    assert sorted(t["parts"] for t in d["tasks"]) == [3_000, 7_000]
    (floor,) = [t for t in client.get("/floor/tasks").json()["items"]]
    assert floor["numbers"] == ["M-103", "M-105"]

    # Five lots can't show a cause: the differences are listed, none is scored or ruled out.
    found = client.post(f"{url}/findings")
    assert found.status_code == 200, found.text
    f = found.json()["findings"]
    assert f["counts"]["too_few"] and f["counts"]["unit"] == "lot" and f["ruled_out"] == []
    assert f["factors"] and all(x["score"] is None for x in f["factors"])


def test_the_plants_numbers_count_pieces_once(client: TestClient, moulding: Seeded) -> None:  # noqa: F811
    health = client.get("/imports/health").json()["plants"][0]
    assert (health["parts"], health["lots"]) == (25_000, 5)
    drop = _up(client, moulding, LOTS.replace(",3000,CUST\n", ",300,CUST\n"), "lots_part.csv")
    warned = [i for i in drop["issues"] if i["code"] == "lot_drops"]
    assert len(warned) == 1 and "2,300 pieces here, but 5,000" in warned[0]["message"]


def test_a_change_without_a_machine_proves_nothing_where_there_are_two(
    client: TestClient,  # noqa: F811
    plant: Seeded,  # noqa: F811
) -> None:
    _load(client, plant, LOTS, "lots.csv", **SAID)
    vague = "When,Operation,Old mould,New mould\n2026-11-21 09:30,Moulding,M-12,M-14\n"
    _load(client, plant, vague, "changes.csv")
    url = _raise(client, plant, serials=["M-105"])
    kinds = {c["kind"] for c in client.get(f"{url}/trace").json()["candidates"]}
    assert kinds == {"lot"}


def test_typed_lots_the_data_holds_are_traced(client: TestClient, moulding: Seeded) -> None:  # noqa: F811
    body = {
        "plant_id": str(moulding.plants["MNS"]), "title": "Short shots", "investigate": True,
        "by_hand": True, "unit_kind": "lot", "lots": [{"number": "M-105", "pieces": 3}],
    }  # fmt: skip
    r = client.post("/ncrs", json=body)
    assert r.status_code == 409 and r.json()["error"]["code"] == "in_plant_data"


def _parts(bad: set[int]) -> str:
    """40 parts, one a minute, alternating between two machines; IM-1's tool changed at 10:20."""
    rows = ["Serial No,Finished,Machine,Tool,Result"]
    for i in range(40):
        rows.append(
            f"S-{i:04d},2026-11-21 10:{i:02d},IM-{i % 2 + 1},{'T1' if i < 20 else 'T2'},"
            f"{'NG' if i in bad else 'OK'}"
        )
    return "\n".join(rows) + "\n"


CHANGES = (
    "When,Machine,Old tool,New tool\n2026-11-21 09:00,IM-1,T0,T1\n"
    "2026-11-21 09:00,IM-2,T0,T1\n2026-11-21 10:20,IM-1,T1,T2\n"
)


def test_most_share_a_run_and_the_others_are_named(client: TestClient, plant: Seeded) -> None:  # noqa: F811
    _load(client, plant, _parts(set()), "parts.csv")
    _load(client, plant, CHANGES, "changes.csv")
    back = ["S-0022", "S-0024", "S-0026", "S-0028", "S-0030", "S-0005"]  # the last ran on IM-2
    url = _raise(client, plant, serials=back)
    trace = client.get(f"{url}/trace").json()
    assert trace["suggested"] is None  # never chosen for the engineer
    (c,) = trace["candidates"]
    assert c["id"] == "tool:IM-1" and c["missing"] == ["S-0005"] and c["parts"] == 10
    shown = client.get(f"{url}/trace", params={"pick": c["id"]}).json()["suggested"]
    assert shown["parts"] == 10 and shown["candidate"]["missing"] == ["S-0005"]

    r = client.post(f"{url}/containment", json={"pick": c["id"]})
    assert r.status_code == 422 and r.json()["error"]["code"] == "reason_needed"
    why = "S-0005 has a handling scratch, not this defect"
    r = client.post(f"{url}/containment", json={"pick": c["id"], "reason": why})
    assert r.status_code == 200, r.text
    assert r.json()["containment"]["why_not_all"] == why
    event = next(
        e for e in client.get(f"{url}/history").json()["items"]
        if e["action"] == "ncr.range_confirmed"
    )  # fmt: skip
    assert event["data"]["missing"] == ["S-0005"] and event["data"]["reason"] == why


def test_rows_already_loaded_mean_one_part_each(owner: psycopg.Connection) -> None:
    cols = owner.execute(
        "SELECT column_name, column_default FROM information_schema.columns "
        "WHERE table_name = 'production_events' AND column_name IN ('unit_kind', 'qty')"
    ).fetchall()
    assert dict(cols) == {"unit_kind": "'serial'::text", "qty": "1"}
