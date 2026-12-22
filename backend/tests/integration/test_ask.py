"""Traceability Q&A over HTTP, against the answer key worked out from the plant files
(database/seeds/ask): six questions, two fake plants."""

import io
import json
import uuid
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import psycopg
import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook  # type: ignore[import-untyped]

from app.core.permissions import Role
from app.modules.ask import knowledge
from tests.demo_data import WEEK47_FIXED, needs_generated
from tests.helpers import Seeded, seed_tenant, set_context
from tests.integration.test_containment import _add_user, _form, _sign_in
from tests.integration.test_import_columns import plant  # noqa: F401 - fixture
from tests.integration.test_imports import _as, _upload, a, b, client  # noqa: F401 - fixtures
from tests.integration.test_lots_and_machines import SAID, _load
from tests.integration.test_ncr_flow import _ai

SEEDS = Path(__file__).resolve().parents[3] / "database" / "seeds"
PATHS = ("/ask", "/ask/answer", "/ask/answer/records", "/ask/answer/file")
INDIA = ZoneInfo("Asia/Kolkata")
KEY = json.loads((SEEDS / "ask" / "answer_key.json").read_text())


def _cases(demo: str, question: str) -> list[dict[str, Any]]:
    return [q for q in KEY[demo]["questions"] if q["question"] == question]


def _case(demo: str, lot: str, *, newer: bool = False) -> dict[str, Any]:
    (found,) = [
        q["answer"]
        for q in _cases(demo, "lot_used")
        if q["values"]["lot"] == lot and ("given" in q) == newer
    ]
    return dict(found)


def _q(t: Seeded, question: str, value: str = "", **more: str) -> dict[str, str]:
    return {"plant_id": str(t.plants["MNS"]), "question": question, "value": value, **more}


def _ask(
    c: TestClient, t: Seeded, value: str = "", question: str = "lot_used", **more: str
) -> dict[str, Any]:
    r = c.get("/ask/answer", params=_q(t, question, value, **more))
    assert r.status_code == 200, r.text
    return dict(r.json())


def _asked(c: TestClient, t: Seeded, case: dict[str, Any]) -> dict[str, Any]:
    """One question of the key, with its values."""
    values = dict(case["values"])
    days = {k: values.pop(k) for k in ("from", "to") if k in values}
    return _ask(c, t, next(iter(values.values()), ""), case["question"], **days)


def _all(
    c: TestClient, t: Seeded, value: str, total: int, question: str = "lot_used", **more: str
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for offset in range(0, total + 200, 200):  # one page more than there is
        q = _q(t, question, value, **more, offset=str(offset), limit="200")
        out += [r["cells"] for r in c.get("/ask/answer/records", params=q).json()["rows"]]
    return out


def _shown(answer: dict[str, Any], table: int = 0) -> list[dict[str, Any]]:
    """The first records, with only the columns the screen has."""
    t = answer["tables"][table]
    return [{c["key"]: r["cells"][c["key"]] for c in t["columns"]} for r in t["rows"]]


def _by_place(answer: dict[str, Any]) -> dict[str, int]:
    """The screen's labels back to the plant's names, to compare with the key."""
    back = {"With the customer": "CUST", "Scrapped": "SCRAP"}
    return {
        back.get(p["label"], p["label"].removeprefix("In stock, ")): p["pieces"]
        for p in answer["group"]["rows"]
    }


def _by_defect(answer: dict[str, Any]) -> dict[str, int]:
    return {p["detail"] or p["label"]: p["pieces"] for p in answer["group"]["rows"]}


def _local(at: str | None) -> str:
    """Plant time, as the key writes it."""
    assert at
    return datetime.fromisoformat(at).astimezone(INDIA).replace(tzinfo=None).isoformat()


def _explain(owner: psycopg.Connection, t: Seeded, name: str, meaning: str) -> None:
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        owner.execute(
            "INSERT INTO stock_locations (tenant_id, plant_id, name, meaning) "
            "VALUES (%s, %s, %s, %s)",
            (t.tenant_id, t.plants["MNS"], name, meaning),
        )


@needs_generated
def test_a_material_lot_on_a_plant_that_tracks_parts(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    job = _upload(_as(client, a), a, WEEK47_FIXED).json()
    assert client.post(f"/imports/{job['id']}/load").status_code == 200
    want = _case("demo_brk220", "ML-8815")

    got = _ask(client, a, " ml-8815 ")  # as people type it
    assert got["status"] == "answered" and got["value"] == "ML-8815"
    assert got["lead"] == "ML-8815 is in 4,874 parts."
    assert got["rest"] == "4,778 are with the customer."
    assert got["pieces"] == got["tables"][0]["total"] == want["pieces"]
    customer = got["group"]["rows"][0]
    notes = want["customer_dispatch_notes"]
    assert customer == {
        "label": "With the customer",
        "pieces": want["locations"]["CUST"],
        "detail": f"{len(notes)} dispatch notes",
        "meaning": "customer",
        "value": "CUST",
    }
    # Nobody has explained WH-2 here, so the screen says that and claims nothing.
    assert got["group"]["rows"][2]["label"] == "WH-2"
    assert got["group"]["rows"][2]["detail"] == "New name, not explained yet"
    assert _by_place(got) == want["locations"]
    assert _shown(got)[0] == {
        "number": want["first"],
        "at": "2026-11-18T00:39:50+00:00",  # 06:09:50 plant time
        "where": "Customer",
        "note": "DSP-8842",
        "source": "Serials, row 4,326",
    }
    rows = _all(client, a, "ML-8815", got["tables"][0]["total"])
    assert len({r["number"] for r in rows}) == len(rows) == want["pieces"]
    assert (
        rows[:5] == [r["cells"] for r in got["tables"][0]["rows"]]
        and rows[-1]["number"] == want["last"]
    )
    assert sorted({r["note"] for r in rows if r["where"] == "Customer"}) == notes

    _explain(owner, a, "WH-2", "stock")
    assert _ask(client, a, "ML-8815")["group"]["rows"][2]["label"] == "In stock, WH-2"

    # A newer export moved the WH-2 parts. The older file stays loaded and must not count twice.
    book = load_workbook(WEEK47_FIXED)
    sheet = book["Serials"]
    head = {c.value: i for i, c in enumerate(sheet[1])}
    later_notes = set()
    for row in sheet.iter_rows(min_row=2):
        if row[head["Loc"]].value == "WH-2":
            row[head["Loc"]].value = "CUST"
        in_lot = want["first"] <= row[head["SerialNo"]].value <= want["last"]  # an unbroken run
        if in_lot and row[head["Loc"]].value == "CUST":
            later_notes.add(row[head["DispNo"]].value)
    out = io.BytesIO()
    book.save(out)
    r = client.post(
        "/imports",
        data={"plant_id": str(a.plants["MNS"])},
        files={"file": ("newer.xlsx", out.getvalue())},
    )
    assert client.post(f"/imports/{r.json()['id']}/load").status_code == 200
    moved = _ask(client, a, "ML-8815")
    later = _case("demo_brk220", "ML-8815", newer=True)
    assert (moved["pieces"], _by_place(moved)) == (later["pieces"], later["locations"])
    assert later_notes > set(notes)  # the WH-2 parts were packed for one more
    assert moved["group"]["rows"][0]["detail"] == f"{len(later_notes)} dispatch notes"
    assert len(_all(client, a, "ML-8815", moved["tables"][0]["total"])) == later["pieces"]

    missing = _ask(client, a, "ML-8851")
    assert missing["status"] == "not_found" and missing["tables"] == []
    assert missing["lead"] == "No material lot ML-8851 in this plant."
    for typed in ("ML-88%", "ML-8815' OR '1'='1", "x" * 80):
        assert _ask(client, a, typed)["status"] == "not_found"

    # Every quality role may ask; IT (Rlabs Studio only, D-029) may not. Another company sees
    # nothing of it, not even that the lot exists.
    for i, role in enumerate(Role):
        _sign_in(client, _add_user(owner, a, role.value, f"ZZ{i:02d}"))
        if role is Role.MES_ENGINEER:
            refused = client.get("/ask/answer", params=_q(a, "lot_used", "ML-8815"))
            assert refused.status_code == 403
        else:
            assert _ask(client, a, "ML-8815")["pieces"] == want["pieces"], role
    _as(client, b)
    assert _ask(client, b, "ML-8815")["status"] == "no_records"
    for path in PATHS:
        assert client.get(path, params=_q(a, "lot_used", "ML-8815")).status_code == 403, path


def test_a_material_lot_on_a_plant_that_tracks_lots(
    client: TestClient,  # noqa: F811
    plant: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    said = SAID | {
        "MT_ACT": ("measurement", "Melt temperature", "°C"),
        "RSN": ("defect", None, None),
    }
    text = (SEEDS / "demo_hsg40" / "lots.csv").read_text()
    _load(client, plant, text, "lots.csv", **said)
    _explain(owner, plant, "WH-A", "stock")
    want = _case("demo_hsg40", "PP-5524")

    got = _ask(client, plant, "PP-5524")
    assert got["lead"] == "PP-5524 is in 180,000 pieces."
    assert got["rest"] == "18,000 are with the customer."
    assert got["tables"][0]["title"] == "Lots" and got["tables"][0]["total"] == len(want["lots"])
    assert (got["pieces"], _by_place(got)) == (want["pieces"], want["locations"])
    assert got["group"]["rows"][1]["detail"] == "In 6 lots"
    assert _shown(got)[0] == {
        "number": "M-191",
        "at": "2026-11-19T08:30:00+00:00",  # finished 14:00 plant time
        "pieces": "5,000",
        "where": "3,000 Customer, 2,000 WH-A",
        "source": "lots.csv, rows 182–183",
    }
    rows = _all(client, plant, "PP-5524", got["tables"][0]["total"])
    assert sorted(r["number"] for r in rows) == want["lots"]

    newer = "\n".join(
        x.replace("WH-A", "CUST") if x.startswith("M-191,") else x for x in text.splitlines()
    )
    _load(client, plant, newer + "\n", "lots_newer.csv", **said)
    moved = _ask(client, plant, "PP-5524")
    later = _case("demo_hsg40", "PP-5524", newer=True)
    assert (moved["pieces"], _by_place(moved)) == (later["pieces"], later["locations"])


def _reload_older(c: TestClient, t: Seeded) -> None:
    """Week 47 twice, as on the demo plant: an older file with some parts in other places, on
    another dispatch note, and with one other force. Loaded first."""
    book = load_workbook(WEEK47_FIXED)
    sheet = book["Serials"]
    head = {c.value: i for i, c in enumerate(sheet[1])}
    for i, row in enumerate(sheet.iter_rows(min_row=2)):
        if row[head["DispNo"]].value == "DSP-8843" and i % 3 == 0:
            row[head["DispNo"]].value = "DSP-8844"  # moved to its real note in the newer file
        if row[head["Loc"]].value == "CUST" and i % 5 == 0:
            row[head["Loc"]].value = "WH-2"
    press = book["PressLog"]
    head = {c.value: i for i, c in enumerate(press[1])}
    for row in press.iter_rows(min_row=2):
        if (
            row[head["SerialNo"]].value == "BRK220-L3-0047815"
            and row[head["Station"]].value == "ST20"
        ):
            row[head["Force_kN"]].value = 180
    out = io.BytesIO()
    book.save(out)
    r = c.post(
        "/imports",
        data={"plant_id": str(t.plants["MNS"])},
        files={"file": ("older.xlsx", out.getvalue())},
    )
    assert c.post(f"/imports/{r.json()['id']}/load").status_code == 200


@needs_generated
def test_the_other_five_questions_on_a_plant_that_tracks_parts(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    _reload_older(_as(client, a), a)
    job = _upload(client, a, WEEK47_FIXED).json()
    assert client.post(f"/imports/{job['id']}/load").status_code == 200
    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        owner.execute(
            "INSERT INTO process_limits (tenant_id, plant_id, part_no, station, parameter, unit, "
            "low, high) VALUES (%s, %s, 'BRK-220', 'ST20', 'press_force', 'kN', 160, 195)",
            (a.tenant_id, a.plants["MNS"]),
        )

    first = client.get("/ask", params={"plant_id": str(a.plants["MNS"])}).json()
    assert [x["question"] for x in first["examples"]] == [
        "lot_used", "history", "tool_parts", "tool_changes", "failures", "dispatch",
    ]  # fmt: skip
    for x in first["examples"]:  # every example the list shows has an answer
        days = {"from": x["value"], "to": x["value"]} if x["question"] == "failures" else {}
        got = _ask(client, a, "" if days else x["value"], x["question"], **days)
        assert got["status"] == "answered" and got["tables"][0]["rows"], x

    # 2. The history of a part
    (case,) = _cases("demo_brk220", "history")
    got, want = _asked(client, a, case), case["answer"]
    number = case["values"]["number"]
    assert got["lead"] == f"{number} is with the customer."
    assert got["rest"] == "Made on 20 November."
    steps = _shown(got)
    assert [
        {"station": s["station"], "tool": s["tool"], "force": s["value"], "at": _local(s["at"])}
        for s in steps
    ] == [
        s | {"force": f"{s['force']:g} kN" + (", limit 195" if s["station"] == "ST20" else "")}
        for s in want["stations"]
    ]
    assert got["tables"][0]["columns"][2]["label"] == "Force"
    assert [r["alert"] for r in got["tables"][0]["rows"]] == [None, "value", None, None]
    assert steps[1]["source"] == "PressLog, row 34,391"
    facts = _shown(got, 1)
    assert {f["what"].upper(): f["number"] for f in facts[:2]} == want["materials"]
    assert (facts[2]["number"], facts[2]["result"]) == (want["checks"][0]["station"], "Passed")
    assert _local(facts[2]["at"]) == want["checks"][0]["at"]
    assert facts[3] == {
        "what": "Dispatch",
        "number": want["dispatch_note"],
        "result": "Customer",
        "at": "2026-11-23",
        "source": "Serials, row 8,599",
    }
    assert len(facts) == 4  # both files hold this part; each fact shows once

    # 3. The parts on a tool
    (case,) = _cases("demo_brk220", "tool_parts")
    got, want = _asked(client, a, case), case["answer"]
    assert got["lead"] == "1,246 parts ran on T-42 since 20 November."
    assert got["pieces"] == want["pieces"] == sum(_by_place(got).values())
    rows = _all(client, a, "t-42", want["pieces"], "tool_parts", **{"from": "2026-11-20"})
    assert len({r["number"] for r in rows}) == len(rows) == want["pieces"]
    assert (rows[0]["number"], rows[-1]["number"]) == (want["first"], want["last"])
    assert (_local(rows[0]["at"]), _local(rows[-1]["at"])) == (want["from"], want["to"])
    assert {r["station"] for r in rows} == set(want["stations"])
    assert rows[0]["source"].startswith("PressLog, row ")
    none = _ask(client, a, "T-42", "tool_parts", to="2026-11-19")
    assert none["lead"] == "Nothing ran on T-42 up to 19 November." and none["tables"] == []
    assert none["status"] == "answered"

    # 4. Tool changes
    (case,) = _cases("demo_brk220", "tool_changes")
    got, want = _asked(client, a, case), case["answer"]["changes"]
    assert got["lead"] == "The tool at ST20 was last changed on 20 November, 21:55."
    assert got["rest"] == "T-41 came out and T-42 went in."
    assert [
        {"out": r["out"], "in": r["in"], "from": _local(r["at"]), "to": _local(r["end"])}
        for r in _shown(got)
    ] == want
    for r in _ask(client, a, "ST10", "tool_changes")["tables"][0]["rows"]:
        assert "OP21" not in json.dumps(r)  # who did it is never shown
    assert _ask(client, a, "ST99", "tool_changes")["status"] == "not_found"

    # 5. Failures
    cracked, day = _cases("demo_brk220", "failures")
    got = _asked(client, a, cracked)
    assert got["lead"] == "159 parts failed on 21 November."
    assert got["pieces"] == cracked["answer"]["pieces"] and got["group"] is None
    assert len(
        {r["number"] for r in _all(client, a, "CRK-01", got["tables"][0]["total"], "failures",
                                   **{"from": "2026-11-21", "to": "2026-11-21"})}
    ) == 159  # fmt: skip
    got = _asked(client, a, day)
    assert got["pieces"] == day["answer"]["pieces"]
    assert _by_defect(got) == day["answer"]["by_defect"]
    quiet = _ask(client, a, "", "failures", **{"from": "2026-12-05", "to": "2026-12-05"})
    assert quiet["lead"] == "No checks are recorded on 5 December."  # not "nothing failed"
    assert _ask(client, a, "XYZ-9", "failures")["status"] == "not_found"

    # 6. A dispatch note
    (case,) = _cases("demo_brk220", "dispatch")
    got, want = _asked(client, a, case), case["answer"]
    assert got["lead"] == "DSP-8844 lists 515 parts." and got["pieces"] == want["pieces"]
    assert got["rest"] == "All are with the customer." and got["note"] == "Dated 19 November."
    assert _by_place(got) == want["locations"]
    rows = _all(client, a, "DSP-8844", want["pieces"], "dispatch")
    numbers = sorted(r["number"] for r in rows)
    assert (numbers[0], numbers[-1], len(set(numbers))) == (want["first"], want["last"], 515)
    assert sorted({r["part_no"] for r in rows}) == want["part_nos"]

    # Whatever is typed, another company sees none of it.
    _as(client, b)
    for x in first["examples"]:
        value = "CRK-01" if x["question"] == "failures" else x["value"]
        got = _ask(client, b, value, x["question"])
        assert got["status"] == "no_records" and got["tables"] == [], x
        for path in PATHS:
            assert client.get(path, params=_q(a, x["question"], value)).status_code == 403


def test_the_other_five_questions_on_a_plant_that_tracks_lots(
    client: TestClient,  # noqa: F811
    plant: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    said = SAID | {
        "MT_ACT": ("measurement", "Melt temperature", "°C"),
        "RSN": ("defect", None, None),
    }
    demo = SEEDS / "demo_hsg40"
    text = (demo / "lots.csv").read_text()
    # An older export of the same lots, with every piece in the warehouse.
    _load(client, plant, text.replace(",CUST,", ",WH-A,"), "lots_older.csv", **said)
    _load(client, plant, text, "lots.csv", **said)
    changes = (demo / "mould_changes.csv").read_text()
    _load(client, plant, changes, "mould_changes.csv", By=("operator", None, None))
    _explain(owner, plant, "WH-A", "stock")

    # 2. The history of a lot
    (case,) = _cases("demo_hsg40", "history")
    got, want = _asked(client, plant, case), case["answer"]
    assert got["lead"] == "M-193 has 5,000 pieces." and got["pieces"] == want["pieces"]
    assert got["rest"] == "Made on 19 November."
    (step,) = _shown(got)
    assert (step["machine"], step["tool"]) == (want["machine"], want["tool"])
    assert got["tables"][0]["columns"][3]["label"] == "Melt temperature"
    assert step["value"].endswith(" °C") and step["source"] == "lots.csv, rows 186–187"
    material, check, finished = _shown(got, 1)
    assert material["number"] == want["material"]
    assert check["result"].startswith(f"{want['rejected']} of {want['checked']} failed")
    assert finished["what"] == "Finished" and _local(finished["at"]) == want["made_to"]
    assert finished["result"] == "3,000 Customer, 2,000 WH-A"

    # 3. The lots on a mould, with the one that was running when it went in
    (case,) = _cases("demo_hsg40", "tool_parts")
    got, want = _asked(client, plant, case), case["answer"]
    assert got["lead"] == "90,000 pieces ran on M-14."
    assert (got["pieces"], _by_place(got)) == (want["pieces"], want["locations"])
    rows = _all(client, plant, "M-14", len(want["lots"]), "tool_parts")
    assert sorted(r["number"] for r in rows) == want["lots"]
    assert got["note"] == ("M-191 was running when the tool was changed, so all of it is counted.")
    # The old mould holds that lot too, and the day it was changed finds it.
    old = _all(client, plant, "M-12", 100, "tool_parts", **{"from": "2026-11-19"})
    assert [r["number"] for r in old] == ["M-189", "M-191"]

    # 4. Mould changes on a machine
    (case,) = _cases("demo_hsg40", "tool_changes")
    got, want = _asked(client, plant, case), case["answer"]["changes"]
    assert got["lead"] == "The tool at IM-1 was last changed on 19 November, 09:30."
    assert [
        {"out": r["out"], "in": r["in"], "from": _local(r["at"])} for r in reversed(_shown(got))
    ] == want

    # 5. Failures are pieces, not lots
    (case,) = _cases("demo_hsg40", "failures")
    got, want = _asked(client, plant, case), case["answer"]
    assert got["lead"] == "56 pieces failed on 20 November."
    assert got["pieces"] == want["pieces"]
    assert sum(p["pieces"] for p in got["group"]["rows"]) == want["pieces"]
    assert [p["pieces"] for p in got["group"]["rows"]] == list(want["by_defect"].values())

    # 6. This plant's files have no dispatch notes
    (case,) = _cases("demo_hsg40", "dispatch")
    assert case["why"] == "no_dispatch_data"
    got = _asked(client, plant, case)
    assert got["status"] == "no_records"
    assert got["lead"] == "This plant has no dispatch notes yet."
    first = client.get("/ask", params={"plant_id": str(plant.plants["MNS"])}).json()
    assert "dispatch" not in [x["question"] for x in first["examples"]]


def test_a_plant_without_material_lots_says_so(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
) -> None:
    got = _ask(_as(client, a), a, "ML-8815")
    assert got["status"] == "no_records"
    assert got["lead"] == "This plant has no material lots yet."
    first = client.get("/ask", params={"plant_id": str(a.plants["MNS"])}).json()
    assert first["examples"] == [] and first["data_from"] is None
    for question, none_yet in {
        "history": "finished parts or lots",
        "tool_parts": "records of which tool made a part",
        "tool_changes": "tool changes",
        "failures": "inspection results",
        "dispatch": "dispatch notes",
    }.items():
        got = _ask(client, a, "X-1", question)
        assert got["status"] == "no_records"
        assert got["lead"] == f"This plant has no {none_yet} yet."
        assert client.get("/ask/answer", params=_q(a, "lot_used", "  ")).status_code == 422
    assert client.get("/ask/answer", params=_q(a, "why", "ML-8815")).status_code == 422


def test_a_plant_the_person_does_not_have(
    client: TestClient,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    """Same company, other plant: their rights there decide, not the company."""
    t = seed_tenant(owner, ("MNS", "PUN"))
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        owner.execute("DELETE FROM memberships WHERE plant_id = %s", (t.plants["PUN"],))
    _as(client, t)
    q = _q(t, "lot_used", "ML-8815") | {"plant_id": str(t.plants["PUN"])}
    for path in PATHS:
        assert client.get(path, params=q).status_code == 403


@pytest.mark.parametrize("path", PATHS)
def test_signed_out_people_cannot_ask(client: TestClient, path: str) -> None:  # noqa: F811
    assert client.get(path).status_code == 401


def _sheet(c: TestClient, t: Seeded, question: str, value: str = "", **more: str) -> Any:
    r = c.get("/ask/answer/file", params=_q(t, question, value, **more))
    assert r.status_code == 200, r.text
    rows = [
        list(x) for x in load_workbook(io.BytesIO(r.content)).active.iter_rows(values_only=True)
    ]
    return r, [x[0] for x in rows[:4]], rows[4], rows[5:]


@needs_generated
def test_the_whole_list_can_be_taken_as_a_file(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
) -> None:
    job = _upload(_as(client, a), a, WEEK47_FIXED).json()
    assert client.post(f"/imports/{job['id']}/load").status_code == 200
    want = _case("demo_brk220", "ML-8815")
    r, about, head, rows = _sheet(client, a, "lot_used", "ml-8815")
    assert r.headers["content-disposition"] == 'attachment; filename="ML-8815-Parts.xlsx"'
    assert about[0] == "ML-8815 is in 4,874 parts. 4,778 are with the customer."
    assert head == ["Part", "Used", "Where now", "Dispatch note", "Source"]
    assert len({x[0] for x in rows}) == len(rows) == want["pieces"]
    places = dict.fromkeys(want["locations"], 0)
    for x in rows:
        places[x[2].removeprefix("Customer (").removeprefix("Scrapped (").rstrip(")")] += 1
    assert places == want["locations"]
    assert rows[0][1] == datetime(2026, 11, 18, 6, 9, 50)  # the plant's clock
    assert rows[0][2:4] == ["Customer (CUST)", "DSP-8842"]

    (cracked, _) = _cases("demo_brk220", "failures")
    _, about, _, rows = _sheet(
        client, a, "failures", "CRK-01", **{"from": "2026-11-21", "to": "2026-11-21"}
    )
    assert len(rows) == 159 and "OP2" not in str(rows)  # never who checked or made it
    assert about[0].startswith("159 parts failed on 21 November.")
    tool = _ask(client, a, "T-42", "tool_parts", **{"from": "2026-11-20"})
    _, _, head, rows = _sheet(client, a, "tool_parts", "T-42", **{"from": "2026-11-20"})
    assert len(rows) == tool["tables"][0]["total"] and "Dispatch note" in head
    assert len(_sheet(client, a, "dispatch", "DSP-8844")[3]) == 515

    # Who took which list is kept; a question without a list has no file.
    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        taken = owner.execute(
            "SELECT data, actor_id FROM audit_events WHERE action = 'ask.list_downloaded' "
            "ORDER BY occurred_at"
        ).fetchall()
    assert [(d["question"], d["value"], d["rows"]) for d, _ in taken][0] == (
        "lot_used", "ML-8815", want["pieces"],
    )  # fmt: skip
    assert len(taken) == 4 and all(who for _, who in taken)
    for q, v in (
        ("lot_used", "ML-9999"),
        ("history", "BRK220-L3-0047815"),
        ("tool_changes", "ST20"),
    ):
        assert client.get("/ask/answer/file", params=_q(a, q, v)).status_code == 404, q
    _as(client, b)
    assert client.get("/ask/answer/file", params=_q(a, "lot_used", "ML-8815")).status_code == 403
    assert client.get("/ask/answer/file", params=_q(b, "lot_used", "ML-8815")).status_code == 404


def _typed(c: TestClient, t: Seeded, text: str, last: dict[str, Any] | None = None) -> Any:
    return c.post("/ask/read", json={"plant_id": str(t.plants["MNS"]), "text": text, "last": last})


@needs_generated
def test_a_typed_question_is_read_as_one_of_the_six(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    job = _upload(_as(client, a), a, WEEK47_FIXED).json()
    assert client.post(f"/imports/{job['id']}/load").status_code == 200
    start = {"plant_id": str(a.plants["MNS"])}

    _ai(monkeypatch, "")
    assert client.get("/ask", params=start).json()["typing"] is False
    off = _typed(client, a, "Where did ML-8815 go?")
    assert (off.status_code, off.json()["error"]["code"]) == (503, "ai_unavailable")

    _ai(monkeypatch, "fake")
    assert client.get("/ask", params=start).json()["typing"] is True
    read = _typed(client, a, "where did ml-8815 go?").json()
    nothing: dict[str, Any] = {"from": None, "to": None, "need": None, "next": []}
    nothing |= {"talk": None, "say": [], "latest": False}
    assert read == {"question": "lot_used", "value": "ML-8815", **nothing}
    # Letters and digits are enough when only one number has them; an unknown one stays as typed.
    assert _typed(client, a, "where did ml8815 go").json()["value"] == "ML-8815"
    assert _typed(client, a, "where did ML-8851 go").json()["value"] == "ML-8851"
    # The records, not the reader, know what kind of thing a number is.
    wrong = _typed(client, a, "brk history of ML-8815").json()
    assert (wrong["question"], wrong["value"]) == ("lot_used", "ML-8815")
    # What people read off a part: the last block of its number, with or without the zeros.
    for short in ("brk part 0047815", "brk part 47815"):
        assert _typed(client, a, short).json()["value"] == "BRK220-L3-0047815"
    assert _typed(client, a, "brk 8815").json()["value"] == "ML-8815"
    # A tool in a question about changes means the station where it was changed.
    put_in = _typed(client, a, "when was T-42 changed").json()
    assert (put_in["question"], put_in["value"]) == ("tool_changes", "ST20")
    # A part's number kept for a question about lots is no lot: ask which.
    part = {"question": "history", "value": "BRK220-L3-0047815", "from": None, "to": None}
    assert _typed(client, a, "ml for the same coil", part).json()["need"] == "value"
    # Anything else about quality goes to the second lane, whole.
    late = _typed(client, a, "what is late?").json()
    assert (late["question"], late["value"]) == ("quality", "what is late?")
    none = _typed(client, a, "hello there").json()
    assert (none["question"], none["next"]) == (None, [])
    # It can't say why, but it can offer what it does know about that number.
    why = _typed(client, a, "why did 0047815 crack").json()
    assert (why["question"], [n["text"] for n in why["next"]]) == (
        None, ["Show BRK220-L3-0047815"],
    )  # fmt: skip
    # "Which parts failed?" means lately. The answer says which days it took.
    lately = _typed(client, a, "which parts failed?").json()
    assert (lately["need"], lately["latest"]) == (None, True)
    assert (lately["from"], lately["to"]) == ("2026-11-15", "2026-11-21")
    assert _typed(client, a, "parts failed on 2026-11-17").json()["latest"] is False
    assert _typed(client, a, "parts failed on all days").json()["from"] is None
    last = {"question": "failures", "value": "", "from": "2026-11-21", "to": "2026-11-21"}
    assert _typed(client, a, "and on 2026-11-17", last).json()["from"] == "2026-11-17"

    # A staff ID never leaves the building: the AI gets a mask in its place.
    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        staff = owner.execute(
            "SELECT operator_id FROM production_events WHERE operator_id IS NOT NULL LIMIT 1"
        ).fetchone()
    assert staff
    _typed(client, a, f"which parts failed for {staff[0]}?")
    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        sent = owner.execute(
            "SELECT request->>'prompt' FROM llm_calls WHERE purpose = 'ask.read_question' "
            "AND tenant_id = %s",
            (a.tenant_id,),
        ).fetchall()
    assert len(sent) == 16  # "hello there" needs no AI
    assert not any(staff[0] in p for (p,) in sent) and any("[P1]" in p for (p,) in sent)

    for bad in ("", "  ", "x" * 301):
        assert _typed(client, a, bad).status_code == 422
    _as(client, b)
    assert _typed(client, a, "Where did ML-8815 go?").status_code == 403


@needs_generated
def test_numbers_offered_while_typing_and_questions_offered_after(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
) -> None:
    job = _upload(_as(client, a), a, WEEK47_FIXED).json()
    assert client.post(f"/imports/{job['id']}/load").status_code == 200

    def offered(text: str) -> list[tuple[str, str]]:
        q = {"plant_id": str(a.plants["MNS"]), "text": text}
        return [(x["label"], x["value"]) for x in client.get("/ask/suggest", params=q).json()]

    assert offered("ml-8815") == [("Material lot", "ML-8815")]
    assert {x for x, _ in offered("88")} >= {"Material lot", "Dispatch note"}
    assert offered("t42") == [("Tool", "T-42")]
    assert ("Part or lot", "BRK220-L3-0047815") in offered("0047815")
    assert len(offered("88")) <= 4
    # Too little to help, or not a number: nothing. A typed % or _ is not a wildcard.
    assert offered("8") == offered("where") == offered("%_1") == []

    # Each offered question works, and comes from this answer's own records.
    lot = _ask(client, a, "ML-8815")
    part = _ask(client, a, "BRK220-L3-0047815", "history")
    assert [n["text"] for n in part["next"]] == ["What else ran on T-42?", "Where did ML-8815 go?"]
    others = [
        _ask(client, a, "T-42", "tool_parts"),
        _ask(client, a, "ST20", "tool_changes"),
        _ask(client, a, "DSP-8844", "dispatch"),
        _ask(client, a, "", "failures"),
    ]
    for answer in (lot, part, *others):
        assert 1 <= len(answer["next"]) <= 2
        for n in answer["next"]:
            days = {k: n[k] for k in ("from", "to") if n[k]}
            assert _ask(client, a, n["value"], n["question"], **days)["status"] == "answered", n

    # One place of an answer: only the parts that are there, and all of them.
    for row in lot["group"]["rows"]:
        there = _all(client, a, "ML-8815", row["pieces"], place=row["value"])
        assert len(there) == row["pieces"]
        assert len({x["where"] for x in there}) == 1

    _as(client, b)
    q = {"plant_id": str(a.plants["MNS"]), "text": "8815"}
    assert client.get("/ask/suggest", params=q).status_code == 403


@needs_generated
def test_each_person_keeps_their_own_chats(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _ai(monkeypatch, "fake")
    job = _upload(_as(client, a), a, WEEK47_FIXED).json()
    assert client.post(f"/imports/{job['id']}/load").status_code == 200
    plant_id, chat = str(a.plants["MNS"]), str(uuid.uuid4())
    here = {"plant_id": plant_id}

    def ask(n: int, text: str, **asked: Any) -> Any:
        body = {**here, "text": text, "chat": {"id": chat, "n": n}, **asked}
        return client.post("/ask/answer", json=body)

    def read(n: int, text: str) -> Any:
        return client.post("/ask/read", json={**here, "text": text, "chat": {"id": chat, "n": n}})

    assert client.get("/ask/chats", params=here).json() == []
    # A question that was read is kept with its answer, not before.
    assert read(1, "where did ML-8815 go?").json()["value"] == "ML-8815"
    assert client.get("/ask/chats", params=here).json() == []
    given = ask(1, "where did ML-8815 go?", question="lot_used", value="ML-8815").json()
    assert given == _ask(client, a, "ML-8815")
    assert read(2, "hello there").json()["question"] is None
    assert read(3, "which parts failed?").json()["latest"] is True
    week = {"question": "failures", "from": "2026-11-15", "to": "2026-11-21"}
    said = ask(3, "which parts failed?", **week, latest=True).json()
    assert said["lead"].endswith("failed from 15 to 21 November.")
    assert said["note"] == "No days were given, so these are the last 7 days of data."
    assert said["next"][-1]["text"] == "What failed on all days?"
    assert (said["next"][-1]["from"], said["next"][-1]["to"]) == (None, None)
    assert ask(3, "which parts failed?", **week).json()["note"] is None
    again = {"question": "failures", "from": "2026-11-21", "to": "2026-11-21"}
    assert ask(3, "which parts failed?", **again).status_code == 200  # takes the place of the first

    (listed,) = client.get("/ask/chats", params=here).json()
    assert (listed["id"], listed["title"]) == (chat, "where did ML-8815 go?")
    turns = client.get(f"/ask/chats/{chat}").json()
    assert [(t["n"], t["outcome"]) for t in turns] == [(1, "done"), (2, "cant"), (3, "done")]
    assert turns[0]["answer"] == given
    assert turns[2]["read"] == {"question": "failures", "value": "", **_days("2026-11-21")}

    # A colleague in the same plant, and another company: no list, no chat, no adding, no deleting.
    colleague = _add_user(owner, a, Role.QUALITY_ENGINEER.value, "ZZ90")
    for sign_in in (partial(_sign_in, client, colleague), partial(_as, client, b)):
        sign_in()
        mine = client.get("/ask/chats", params=here)
        assert mine.status_code == 403 or mine.json() == []
        assert client.get(f"/ask/chats/{chat}").status_code == 404
        assert client.delete(f"/ask/chats/{chat}").status_code == 404
        assert ask(4, "x", question="lot_used", value="ML-8815").status_code in (403, 404)

    _as(client, a)
    assert len(client.get(f"/ask/chats/{chat}").json()) == 3
    assert client.delete(f"/ask/chats/{chat}").status_code == 204
    assert client.get("/ask/chats", params=here).json() == []
    assert client.get(f"/ask/chats/{chat}").status_code == 404


def _days(day: str) -> dict[str, str]:
    return {"from": day, "to": day}


@needs_generated
def test_anything_about_quality_is_answered_from_the_plants_own_records(
    client: TestClient,  # noqa: F811
    a: Seeded,  # noqa: F811
    b: Seeded,  # noqa: F811
    owner: psycopg.Connection,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _ai(monkeypatch, "fake")
    job = _upload(_as(client, a), a, WEEK47_FIXED).json()
    assert client.post(f"/imports/{job['id']}/load").status_code == 200
    made = client.post("/ncrs", json=_form(a, [], investigate=False))
    assert made.status_code == 201, made.text
    number, ncr_id = made.json()["number"], made.json()["id"]
    plant_id, chat = str(a.plants["MNS"]), str(uuid.uuid4())

    def tell(text: str, n: int = 1, to: str = plant_id, chat_id: str = chat) -> Any:
        body = {"plant_id": to, "text": text, "about": text, "chat": {"id": chat_id, "n": n}}
        return client.post("/ask/tell", json=body)

    told = tell(f"who is the customer of {number}?").json()
    assert told["status"] == "answered"
    # The two sentences the test provider makes up never reach the person.
    assert (len(told["lines"]), told["left_out"]) == (1, 2)
    assert number in told["lines"][0]["text"]
    assert {"kind": "ncr", "ref": ncr_id}.items() <= told["sources"][0].items()
    assert tell("nothing about this?", 2).json()["status"] == "nothing"

    # Customers stay here: the AI only ever gets a stand-in.
    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        sent = owner.execute(
            "SELECT request->>'prompt' FROM llm_calls WHERE purpose = 'ask.tell' "
            "AND tenant_id = %s",
            (a.tenant_id,),
        ).fetchall()
    assert len(sent) == 2
    assert all("OEM-A" not in p and number in p for (p,) in sent)
    assert any("[CUSTOMER 1]" in p for (p,) in sent)
    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        hidden = owner.execute(
            "SELECT customer, display_name FROM ncrs JOIN users ON users.id = ncrs.created_by "
            "WHERE ncrs.id = %s",
            (ncr_id,),
        ).fetchone()
    assert hidden and not any(name in p for name in hidden for (p,) in sent)

    # Kept in the chat like any other answer.
    kept = client.get(f"/ask/chats/{chat}").json()
    assert [t["read"]["question"] for t in kept] == ["quality", "quality"]
    assert kept[0]["answer"] == told

    # Small talk is answered without AI, and the first real question names the chat.
    talk = {"id": str(uuid.uuid4()), "n": 1}
    body = {"plant_id": plant_id, "text": "good morning", "chat": talk}
    hi = client.post("/ask/read", json=body).json()
    assert (hi["question"], hi["talk"], hi["say"][0]) == (None, "hello", "Good morning.")
    assert (
        client.get("/ask/chats", params={"plant_id": plant_id}).json()[0]["title"] == "good morning"
    )
    body = {"plant_id": plant_id, "text": "what is late?", "about": "what is late?"}
    assert client.post("/ask/tell", json={**body, "chat": {**talk, "n": 2}}).status_code == 200
    assert (
        client.get("/ask/chats", params={"plant_id": plant_id}).json()[0]["title"]
        == "what is late?"
    )
    kept = client.get(f"/ask/chats/{talk['id']}").json()
    assert [t["read"].get("talk") for t in kept] == ["hello", None]

    # A reply with nothing that holds up is asked for once more, then given up on.
    asked: list[int] = []

    def slips(then: list[dict[str, Any]]) -> None:
        asked.clear()

        def fake(_: str, sources: list[knowledge.Source]) -> dict[str, Any]:
            asked.append(1)
            return then[min(len(asked), len(then)) - 1]

        monkeypatch.setattr(knowledge, "fake", fake)

    bad = {"found": True, "sentences": [{"text": "Two are late.", "cites": []}]}
    good = {"found": True, "sentences": [{"text": "One NCR is here.", "cites": ["C1"]}]}
    slips([bad, good])
    assert (tell("what is here?", 3).json()["status"], len(asked)) == ("answered", 2)
    slips([bad])
    assert (tell("what is here?", 4).json()["status"], len(asked)) == ("nothing", 2)

    # Another company, even with the same plant code, can't ask here and finds none of it.
    _as(client, b)
    assert tell("what is late?").status_code == 403
    there = str(b.plants["MNS"])
    assert tell("what is late?", to=there).status_code == 404  # nor write in this person's chat
    theirs = tell(f"who is the customer of {number}?", to=there, chat_id=str(uuid.uuid4()))
    assert theirs.status_code == 200, theirs.text
    assert ncr_id not in theirs.text and "OEM-A" not in theirs.text

    _ai(monkeypatch, "")
    off = tell("what is late?", to=there, chat_id=str(uuid.uuid4()))
    assert (off.status_code, off.json()["error"]["code"]) == (503, "ai_unavailable")
