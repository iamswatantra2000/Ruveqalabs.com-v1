"""T0.5: RLS. A tenant sees and writes only its own rows; a user sees only their plants."""

import asyncio
import uuid

import psycopg
import pytest
from psycopg import sql

from app.core.db import make_engine, make_sessionmaker, tenant_transaction, unscoped_transaction
from app.core.tenancy import TenantContext
from app.modules.identity.repository import tenant_for_login_id
from app.modules.tenancy.repository import tenant_for_slug
from tests.helpers import APP_URL, Seeded, login_digest_for, seed_tenant, set_context

ALL_TABLES = ("tenants", "plants", "users", "memberships", "ncrs", "audit_events")


def _count(conn: psycopg.Connection, table: str) -> int:
    row = conn.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table))).fetchone()
    assert row is not None
    return int(row[0])


def _ids(conn: psycopg.Connection, table: str) -> set[uuid.UUID]:
    query = sql.SQL("SELECT id FROM {}").format(sql.Identifier(table))
    return {r[0] for r in conn.execute(query).fetchall()}


@pytest.fixture
def two_tenants(owner: psycopg.Connection) -> tuple[Seeded, Seeded]:
    return seed_tenant(owner, ("MNS", "PUN")), seed_tenant(owner, ("MNS",))


def test_every_tenant_table_has_forced_rls_and_a_policy(owner: psycopg.Connection) -> None:
    # Discovered, not listed: any future table with a tenant_id column must also pass.
    rows = owner.execute("""
        SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity,
               (SELECT count(*) FROM pg_policy p WHERE p.polrelid = c.oid)
        FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'public' AND c.relkind IN ('r', 'p')
          AND (c.relname = 'tenants' OR EXISTS (
                SELECT 1 FROM pg_attribute a
                WHERE a.attrelid = c.oid AND a.attname = 'tenant_id' AND NOT a.attisdropped))
    """).fetchall()
    assert {r[0] for r in rows} >= set(ALL_TABLES)
    unprotected = [r[0] for r in rows if not (r[1] and r[2] and r[3] >= 1)]
    assert unprotected == [], f"tables without forced RLS + policy: {unprotected}"


@pytest.mark.usefixtures("two_tenants")
@pytest.mark.parametrize("role", ["app_conn", "owner"])
def test_no_context_sees_nothing(role: str, request: pytest.FixtureRequest) -> None:
    conn: psycopg.Connection = request.getfixturevalue(role)
    for table in ALL_TABLES:
        assert _count(conn, table) == 0, f"{role} sees {table} rows without a tenant context"


def test_tenant_sees_only_its_own_rows(
    app_conn: psycopg.Connection, two_tenants: tuple[Seeded, Seeded]
) -> None:
    a, b = two_tenants
    with app_conn.transaction():
        set_context(app_conn, a.tenant_id, a.plant_ids)
        assert _ids(app_conn, "tenants") == {a.tenant_id}
        assert _ids(app_conn, "plants") == set(a.plant_ids)
        assert _ids(app_conn, "users") == {a.user_id}
        assert _ids(app_conn, "ncrs") == set(a.ncrs.values())
        # Asking for B's rows by id still returns nothing.
        assert app_conn.execute(
            "SELECT count(*) FROM ncrs WHERE id = %s", (b.ncrs["MNS"],)
        ).fetchone() == (0,)


def test_cannot_insert_rows_for_another_tenant(
    app_conn: psycopg.Connection, two_tenants: tuple[Seeded, Seeded]
) -> None:
    a, b = two_tenants
    with pytest.raises(psycopg.errors.InsufficientPrivilege, match="row-level security"):
        with app_conn.transaction():
            set_context(app_conn, a.tenant_id, a.plant_ids)
            app_conn.execute(
                "INSERT INTO audit_events (tenant_id, actor_type, action, entity_type) "
                "VALUES (%s, 'system', 'sneak', 'test')",
                (b.tenant_id,),
            )


def test_cannot_update_or_delete_another_tenants_rows(
    app_conn: psycopg.Connection, owner: psycopg.Connection, two_tenants: tuple[Seeded, Seeded]
) -> None:
    a, b = two_tenants
    target = b.ncrs["MNS"]
    with app_conn.transaction():
        set_context(app_conn, a.tenant_id, a.plant_ids)
        upd = app_conn.execute("UPDATE ncrs SET title = 'hacked' WHERE id = %s", (target,))
        dele = app_conn.execute("DELETE FROM ncrs WHERE id = %s", (target,))
        assert (upd.rowcount, dele.rowcount) == (0, 0)
    with owner.transaction():
        set_context(owner, b.tenant_id, b.plant_ids)
        assert owner.execute("SELECT title FROM ncrs WHERE id = %s", (target,)).fetchone() == (
            "BRK-220 cracks",
        )


def test_cannot_move_own_row_into_another_tenant(
    app_conn: psycopg.Connection, two_tenants: tuple[Seeded, Seeded]
) -> None:
    a, b = two_tenants
    with pytest.raises((psycopg.errors.InsufficientPrivilege, psycopg.errors.ForeignKeyViolation)):
        with app_conn.transaction():
            set_context(app_conn, a.tenant_id, a.plant_ids)
            app_conn.execute(
                "UPDATE ncrs SET tenant_id = %s WHERE id = %s", (b.tenant_id, a.ncrs["MNS"])
            )


def test_user_sees_only_ncrs_in_their_plants(
    app_conn: psycopg.Connection, two_tenants: tuple[Seeded, Seeded]
) -> None:
    a, _ = two_tenants
    only_mns = [a.plants["MNS"]]
    with app_conn.transaction():
        set_context(app_conn, a.tenant_id, only_mns)
        assert _ids(app_conn, "ncrs") == {a.ncrs["MNS"]}
        assert _ids(app_conn, "plants") == {a.plants["MNS"]}
    with pytest.raises(psycopg.errors.InsufficientPrivilege, match="row-level security"):
        with app_conn.transaction():
            set_context(app_conn, a.tenant_id, only_mns)
            app_conn.execute(
                "INSERT INTO ncrs (tenant_id, plant_id, number, title, created_by) "
                "VALUES (%s, %s, 'NCR-PUN-2026-099', 'other plant', %s)",
                (a.tenant_id, a.plants["PUN"], a.user_id),
            )


def test_context_ends_with_the_transaction(
    app_conn: psycopg.Connection, two_tenants: tuple[Seeded, Seeded]
) -> None:
    a, _ = two_tenants
    with app_conn.transaction():
        set_context(app_conn, a.tenant_id, a.plant_ids)
        assert _count(app_conn, "ncrs") == 2
    # Same connection (as a pool would reuse it), next transaction: nothing left behind.
    assert _count(app_conn, "ncrs") == 0
    with pytest.raises(psycopg.errors.InsufficientPrivilege), app_conn.transaction():
        set_context(app_conn, a.tenant_id, a.plant_ids)
        app_conn.execute("SELECT 1")
        raise psycopg.errors.InsufficientPrivilege("force rollback")
    assert _count(app_conn, "ncrs") == 0


def test_lookup_functions_return_only_a_tenant_id(
    owner: psycopg.Connection, app_conn: psycopg.Connection, two_tenants: tuple[Seeded, Seeded]
) -> None:
    a, b = two_tenants
    by_email = "SELECT auth_tenant_by_email(%s)"
    assert app_conn.execute(by_email, (a.email,)).fetchone() == (a.tenant_id,)
    assert app_conn.execute(by_email, (f"  {b.email.upper()} ",)).fetchone() == (b.tenant_id,)
    assert app_conn.execute(by_email, ("nobody@nowhere.example",)).fetchone() == (None,)
    by_login = "SELECT auth_tenant_by_login_id(%s)"
    assert app_conn.execute(by_login, (login_digest_for(b.email),)).fetchone() == (b.tenant_id,)
    assert app_conn.execute(by_login, ("0" * 64,)).fetchone() == (None,)
    by_slug = "SELECT auth_tenant_by_slug(%s)"
    assert app_conn.execute(by_slug, (a.slug,)).fetchone() == (a.tenant_id,)
    assert app_conn.execute(by_slug, ("no-such-workspace",)).fetchone() == (None,)

    # The functions are the only door: direct reads still see nothing without a context.
    assert _count(app_conn, "users") == 0
    # Owned by a role that cannot log in; they return a uuid and nothing else.
    rows = owner.execute("""
        SELECT p.proname, r.rolcanlogin, r.rolbypassrls, p.prorettype::regtype::text, p.prosecdef
        FROM pg_proc p JOIN pg_roles r ON r.oid = p.proowner
        WHERE p.proname IN
            ('auth_tenant_by_email', 'auth_tenant_by_slug', 'auth_tenant_by_login_id')
    """).fetchall()
    assert sorted(rows) == [
        ("auth_tenant_by_email", False, True, "uuid", True),
        ("auth_tenant_by_login_id", False, True, "uuid", True),
        ("auth_tenant_by_slug", False, True, "uuid", True),
    ]


def test_async_helpers_bind_one_tenant_per_transaction(two_tenants: tuple[Seeded, Seeded]) -> None:
    a, b = two_tenants

    async def run() -> None:
        engine = make_engine(APP_URL)
        sessions = make_sessionmaker(engine)
        try:
            from sqlalchemy import text

            async with tenant_transaction(
                sessions, TenantContext.of(a.tenant_id, a.plant_ids)
            ) as s:
                ids = set((await s.execute(text("SELECT id FROM ncrs"))).scalars())
                assert ids == set(a.ncrs.values())
            async with unscoped_transaction(sessions) as s:
                assert (await s.execute(text("SELECT count(*) FROM ncrs"))).scalar_one() == 0
                assert await tenant_for_login_id(s, login_digest_for(b.email)) == b.tenant_id
                assert await tenant_for_slug(s, a.slug) == a.tenant_id
                assert await tenant_for_login_id(s, "0" * 64) is None
        finally:
            await engine.dispose()

    asyncio.run(run())
