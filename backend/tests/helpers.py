"""Test helpers: test-database URLs, Alembic config, and RLS-aware seeding."""

import argparse
import hashlib
import os
import uuid
from dataclasses import dataclass
from pathlib import Path

import psycopg
from alembic.config import Config
from sqlalchemy.engine import make_url

from app.core.config import Settings, get_settings
from app.modules.identity import employee_ids
from scripts.demo_plant import add_settings

BACKEND_DIR = Path(__file__).resolve().parents[1]


def _test_url(url: str) -> str:
    u = make_url(url)
    return u.set(database=f"{u.database}_test").render_as_string(hide_password=False)


def libpq(url: str) -> str:
    """SQLAlchemy URL -> plain libpq URL for psycopg."""
    return url.replace("postgresql+psycopg://", "postgresql://", 1)


# Always the *_test database, never the dev one.
OWNER_URL = _test_url(get_settings().migrations_database_url)
APP_URL = _test_url(get_settings().database_url)


def alembic_config() -> Config:
    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    cfg.cmd_opts = argparse.Namespace(x=[f"db_url={OWNER_URL}"])
    return cfg


def set_context(
    conn: psycopg.Connection, tenant_id: uuid.UUID, plant_ids: list[uuid.UUID] | tuple[()] = ()
) -> None:
    """SET LOCAL the tenant context; call inside `with conn.transaction():`."""
    conn.execute(
        "SELECT set_config('app.tenant_id', %s, true), set_config('app.plant_ids', %s, true)",
        (str(tenant_id), "{" + ",".join(map(str, plant_ids)) + "}"),
    )


@dataclass
class Seeded:
    tenant_id: uuid.UUID
    slug: str
    plants: dict[str, uuid.UUID]  # code -> id
    user_id: uuid.UUID
    email: str
    ncrs: dict[str, uuid.UUID]  # plant code -> ncr id

    @property
    def plant_ids(self) -> list[uuid.UUID]:
        return list(self.plants.values())


def login_id_for(who: str) -> str:
    """The test Employee ID of a person (by email): deterministic, so tests can sign in."""
    return employee_ids.from_bytes(hashlib.sha256(f"test/{who}".encode()).digest())


def login_digest_for(who: str) -> str:
    normalized = employee_ids.normalize(login_id_for(who))
    assert normalized is not None
    return employee_ids.digest(normalized, Settings().login_id_pepper)


def seed_tenant(
    owner: psycopg.Connection,
    plant_codes: tuple[str, ...] = ("MNS",),
    time_zone: str = "Asia/Kolkata",
    demo_settings: bool = True,
) -> Seeded:
    """Tenant + plants + one QE user + one NCR per plant. FORCE RLS binds the owner too, so
    seeding runs inside the new tenant's own context."""
    tid = uuid.uuid4()
    slug = f"t-{tid.hex[:10]}"
    plants = {code: uuid.uuid4() for code in plant_codes}
    email = f"qe@{slug}.example"
    with owner.transaction():
        set_context(owner, tid, list(plants.values()))
        owner.execute("INSERT INTO tenants (id, slug, name) VALUES (%s, %s, %s)", (tid, slug, slug))
        for code, pid in plants.items():
            owner.execute(
                "INSERT INTO plants (id, tenant_id, code, name, time_zone) "
                "VALUES (%s, %s, %s, %s, %s)",
                (pid, tid, code, f"Plant {code}", time_zone),
            )
            if demo_settings:  # False: a brand-new plant, only its time zone is known
                add_settings(owner, tid, pid)
        user_id = owner.execute(
            "INSERT INTO users (tenant_id, email, display_name, state, login_id_hash, "
            "login_id_hint, login_id_issued_at) "
            "VALUES (%s, %s, 'QE', 'active', %s, %s, now()) RETURNING id",
            (tid, email, login_digest_for(email), login_id_for(email)[-4:]),
        ).fetchone()[0]  # type: ignore[index]
        owner.execute(
            "INSERT INTO memberships (tenant_id, user_id, plant_id, roles) "
            "SELECT %s, %s, unnest(%s::uuid[]), ARRAY['quality_engineer']",
            (tid, user_id, list(plants.values())),
        )
        ncrs = {
            code: owner.execute(
                "INSERT INTO ncrs (tenant_id, plant_id, number, title, created_by) "
                "VALUES (%s, %s, %s, 'BRK-220 cracks', %s) RETURNING id",
                (tid, pid, f"NCR-{code}-2026-014", user_id),
            ).fetchone()[0]  # type: ignore[index]
            for code, pid in plants.items()
        }
    return Seeded(tid, slug, plants, user_id, email, ncrs)


# Parts of the suite can run side by side when each has its own database and Redis number.
TEST_REDIS = os.environ.get("TEST_REDIS_URL", "redis://localhost:6379/15")


def api_settings(**overrides: object) -> Settings:
    """App settings for API tests: test DB as the app role, Redis db 15, plain-http cookies."""
    base: dict[str, object] = {
        "app_env": "test",
        "database_url": APP_URL,
        "redis_url": TEST_REDIS,
        "session_cookie_secure": False,  # TestClient talks plain http
    }
    return Settings(**{**base, **overrides})  # type: ignore[arg-type]
