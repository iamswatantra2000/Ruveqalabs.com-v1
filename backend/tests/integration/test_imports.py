"""Slice 1 over HTTP: upload -> report -> load -> counts -> duplicate blocked -> rollback, and a
second tenant never sees any of it. Storage is in memory; Postgres and RLS are real."""

import io
import re
import uuid
import zipfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import psycopg
import pytest
import redis
from fastapi.testclient import TestClient
from psycopg import sql

from app.main import create_app
from tests.demo_data import BROKEN, WEEK47, WEEK47_FIXED, needs_generated
from tests.helpers import Seeded, api_settings, login_id_for, seed_tenant, set_context

MES_TABLES = (
    "production_events",
    "process_parameters",
    "material_consumption",
    "quality_results",
    "equipment_events",
)


def _ready(owner: psycopg.Connection, t: Seeded, role: str = "quality_engineer") -> Seeded:
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        owner.execute("UPDATE memberships SET roles = ARRAY[%s]", (role,))
    return t


@pytest.fixture
def a(owner: psycopg.Connection) -> Seeded:
    return _ready(owner, seed_tenant(owner))


@pytest.fixture
def b(owner: psycopg.Connection) -> Seeded:
    return _ready(owner, seed_tenant(owner))


@pytest.fixture
def client(r: redis.Redis) -> Iterator[TestClient]:
    with TestClient(create_app(api_settings(storage_backend="memory"))) as c:
        yield c


def _as(client: TestClient, t: Seeded) -> TestClient:
    client.cookies.clear()
    resp = client.post("/auth/sign-in", json={"employee_id": login_id_for(t.email)})
    assert resp.status_code == 200, resp.text
    return client


def _upload(client: TestClient, t: Seeded, path: Path) -> Any:
    return client.post(
        "/imports",
        data={"plant_id": str(t.plants["MNS"])},
        files={"file": (path.name, path.read_bytes())},
    )


def _rows(owner: psycopg.Connection, t: Seeded, table: str, job: str | None = None) -> int:
    with owner.transaction():
        set_context(owner, t.tenant_id, t.plant_ids)
        q = sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table))
        if job:
            q = q + sql.SQL(" WHERE import_job_id = %s")
        row = owner.execute(q, (job,) if job else None).fetchone()
    assert row is not None
    return int(row[0])


@needs_generated
def test_screen_file_reports_errors_and_cannot_load(client: TestClient, a: Seeded) -> None:
    resp = _upload(_as(client, a), a, WEEK47)
    assert resp.status_code == 201, resp.text
    job = resp.json()
    assert job["number"] == "IMP-0001" and job["status"] == "has_errors"
    assert job["template"] == "Line 3 export v2"
    s = job["summary"]
    assert (s["rows_checked"], s["ready"], s["warnings"], s["errors"]) == (78798, 78612, 164, 22)
    assert [x["rows"] for x in job["sheets"]] == [9840, 39360, 19680, 6, 9912]

    detail = client.get(f"/imports/{job['id']}").json()
    errors = [i for i in detail["issues"] if i["level"] == "error"]
    assert len(errors) == 22 and errors[0]["row"] == 4118 and errors[0]["sheet"] == "PressLog"

    refused = client.post(f"/imports/{job['id']}/load")
    assert refused.status_code == 409 and refused.json()["error"]["code"] == "import_has_errors"


@needs_generated
def test_fixed_file_loads_blocks_a_repeat_and_rolls_back(
    client: TestClient, a: Seeded, owner: psycopg.Connection
) -> None:
    job = _upload(_as(client, a), a, WEEK47_FIXED).json()
    assert job["status"] == "ready" and job["summary"]["errors"] == 0

    loaded = client.post(f"/imports/{job['id']}/load")
    assert loaded.status_code == 200, loaded.text
    counts = loaded.json()["loaded_counts"]
    assert counts["process_parameters"] == 39360
    assert counts["material_consumption"] == 19680
    assert counts["quality_results"] == 9912
    assert counts["equipment_events"] == 6
    assert counts["production_events"] > 49200  # + dispatched rows from the Serials sheet
    for table in MES_TABLES:  # every row carries this job
        assert _rows(owner, a, table) == _rows(owner, a, table, job["id"]) == counts[table]
    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        cracked = owner.execute(
            "SELECT count(*) FROM quality_results WHERE defect_code = 'CRK-01' "
            "AND raw_value = 'cracked'"
        ).fetchone()
    assert cracked == (164,)

    health = client.get("/imports/health").json()["plants"][0]
    assert health["parts"] == 9840 and health["stations"] == ["ST10", "ST20", "ST30", "ST40"]
    assert health["last_import"]["number"] == job["number"]

    again = _upload(client, a, WEEK47_FIXED)
    assert again.status_code == 409 and again.json()["error"]["code"] == "duplicate_file"
    assert job["number"] in again.json()["error"]["message"]

    rolled = client.post(f"/imports/{job['id']}/rollback")
    assert rolled.status_code == 200 and rolled.json()["status"] == "rolled_back"
    assert all(_rows(owner, a, t) == 0 for t in MES_TABLES)
    assert client.post(f"/imports/{job['id']}/load").status_code == 409
    assert _upload(client, a, WEEK47_FIXED).status_code == 201  # file is free again

    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        actions = [
            r[0]
            for r in owner.execute(
                "SELECT action FROM audit_events WHERE entity_id = %s ORDER BY occurred_at",
                (job["id"],),
            ).fetchall()
        ]
    assert actions == ["import.uploaded", "import.loaded", "import.rolled_back"]


def test_rollback_leaves_other_imports(
    client: TestClient, a: Seeded, owner: psycopg.Connection
) -> None:
    _as(client, a)
    first = _upload(client, a, BROKEN / "mini_clean.xlsx").json()
    second = _upload(client, a, BROKEN / "b11_units.xlsx").json()  # warnings only: loads
    for job in (first, second):
        assert client.post(f"/imports/{job['id']}/load").status_code == 200
    kept = _rows(owner, a, "process_parameters", second["id"])
    assert kept > 0

    client.post(f"/imports/{first['id']}/rollback")
    assert _rows(owner, a, "process_parameters", first["id"]) == 0
    assert _rows(owner, a, "process_parameters", second["id"]) == kept


def test_tenant_b_never_sees_tenant_a_imports(
    client: TestClient, a: Seeded, b: Seeded, owner: psycopg.Connection
) -> None:
    job = _upload(_as(client, a), a, BROKEN / "mini_clean.xlsx").json()
    client.post(f"/imports/{job['id']}/load")
    assert _rows(owner, a, "production_events") > 0

    _as(client, b)
    assert client.get("/imports").json()["items"] == []
    assert client.get(f"/imports/{job['id']}").status_code == 404
    assert client.post(f"/imports/{job['id']}/rollback").status_code == 404
    assert client.get("/imports/health").json()["plants"][0]["parts"] == 0
    assert all(_rows(owner, b, t) == 0 for t in MES_TABLES)
    # B may upload the same bytes: duplicates are per tenant.
    assert _upload(client, b, BROKEN / "mini_clean.xlsx").status_code == 201


@pytest.mark.parametrize(
    ("name", "code"),
    [
        ("b13_not_a_workbook.xlsx", "not_excel_or_csv"),
        ("b13_empty.xlsx", "no_rows"),
        ("b12_csv_locale.csv", "csv_not_yet"),
    ],
)
def test_unreadable_files_are_refused(client: TestClient, a: Seeded, name: str, code: str) -> None:
    resp = _upload(_as(client, a), a, BROKEN / name)
    assert resp.status_code == 422 and resp.json()["error"]["code"] == code


def test_only_importers_can_upload(client: TestClient, owner: psycopg.Connection) -> None:
    auditor = _ready(owner, seed_tenant(owner), role="auditor")
    resp = _upload(_as(client, auditor), auditor, BROKEN / "mini_clean.xlsx")
    assert resp.status_code == 403
    assert client.post(f"/imports/{uuid.uuid4()}/load").status_code == 403


def _slash_dates() -> bytes:
    """mini_clean.xlsx with every typed date rewritten so it could be read two ways:
    14-11-2026 -> 05/11/2026 (5 November, or May 11?)."""

    def slash(m: re.Match[bytes]) -> bytes:
        return b"%02d/11/2026" % (int(m[1]) % 10 + 1)

    out = io.BytesIO()
    with zipfile.ZipFile(BROKEN / "mini_clean.xlsx") as src, zipfile.ZipFile(out, "w") as dst:
        for name in src.namelist():
            dst.writestr(name, re.sub(rb"\b(\d\d)-11-2026", slash, src.read(name)))
    return out.getvalue()


def test_unclear_dates_are_asked_before_loading(
    client: TestClient, a: Seeded, b: Seeded, owner: psycopg.Connection
) -> None:
    _as(client, a)
    resp = client.post(
        "/imports",
        data={"plant_id": str(a.plants["MNS"])},
        files={"file": ("slashes.xlsx", _slash_dates())},
    )
    assert resp.status_code == 201, resp.text
    job = resp.json()
    url = f"/imports/{job['id']}"
    assert job["status"] == "needs_answer" and job["read_as"] == {}
    assert [q["key"] for q in job["questions"]] == ["date_order"]

    def code(r: Any) -> tuple[int, str]:
        return r.status_code, r.json()["error"]["code"]

    assert code(client.post(f"{url}/load")) == (409, "import_needs_answer")
    assert code(client.post(f"{url}/format", json={"decimal": "."})) == (422, "not_asked")
    assert code(client.post(f"{url}/format", json={})) == (422, "not_asked")
    assert client.post(f"{url}/format", json={"date_order": "ymd"}).status_code == 422
    _as(client, b)
    assert client.post(f"{url}/format", json={"date_order": "dmy"}).status_code == 404

    # Answer, change the answer, then load with the last one.
    _as(client, a)
    assert client.post(f"{url}/format", json={"date_order": "mdy"}).json()["read_as"] == {
        "date_order": "mdy"
    }
    done = client.post(f"{url}/format", json={"date_order": "dmy"}).json()
    assert done["status"] == "ready" and done["summary"]["errors"] == 0, done["issues"]
    assert client.post(f"{url}/load").json()["status"] == "loaded"
    assert code(client.post(f"{url}/format", json={"date_order": "mdy"})) == (409, "import_closed")
    with owner.transaction():
        set_context(owner, a.tenant_id, a.plant_ids)
        months = owner.execute(
            "SELECT DISTINCT extract(month FROM ts AT TIME ZONE 'Asia/Kolkata')::int "
            "FROM process_parameters"
        ).fetchall()
        audits = owner.execute(
            "SELECT count(*) FROM audit_events WHERE action = 'import.format_set'"
        ).fetchone()
    assert months == [(11,)] and audits == (2,)
