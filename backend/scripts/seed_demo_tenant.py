"""Seed the demo tenant (BRK-220 / NCR-MNS-2026-014) plus a second tenant for RLS checks.

Usage (from backend/):  uv run python -m scripts.seed_demo_tenant
Idempotent: re-running updates passwords and memberships, never duplicates rows.
Fake data only. Runs as the owner role; FORCE RLS binds it too, so each tenant is written
inside its own tenant context.
"""

import uuid
from dataclasses import dataclass

import psycopg
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.config import ROOT_ENV_FILE, get_settings
from app.modules.identity.passwords import check_new_password, hash_password

NAMESPACE = uuid.UUID("6f1d0c4e-3b52-4c1e-9a77-2f5f0e0b2201")  # stable ids across re-runs


class SeedSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT_ENV_FILE, extra="ignore")
    # Local-only demo password; see .env.example. Never used outside local/dev.
    seed_password: str = "brk220-demo-local-only"  # noqa: S105 - local demo default


def _id(*parts: str) -> uuid.UUID:
    return uuid.uuid5(NAMESPACE, "/".join(parts))


@dataclass(frozen=True)
class DemoUser:
    email: str
    employee_id: str | None
    display_name: str
    roles: list[str]


@dataclass(frozen=True)
class DemoTenant:
    slug: str
    name: str
    plants: list[tuple[str, str]]  # (code, name)
    users: list[DemoUser]


QE = ["quality_engineer"]
TENANTS = [
    DemoTenant(
        "demo",
        "Demo Brackets (fake)",
        [("MNS", "Plant 1 · Line 3")],
        [
            DemoUser("qe@demo.example", "QE07", "Quality engineer", QE),
            # Ticks containment tasks on the floor view (Slice 2).
            DemoUser(
                "supervisor@demo.example",
                "SV04",
                "Production supervisor",
                ["production_supervisor"],
            ),
        ],
    ),
    DemoTenant(
        "other",
        "Other Tenant (fake)",
        [("PUN", "Plant 2")],
        [DemoUser("qe@other.example", None, "Quality engineer", QE)],
    ),
]

SET_CONTEXT = "SELECT set_config('app.tenant_id', %s, true), set_config('app.plant_ids', %s, true)"


def seed(conn: psycopg.Connection, password: str) -> None:
    pw_hash = hash_password(password)
    for t in TENANTS:
        tid = _id(t.slug)
        plant_ids = {code: _id(t.slug, "plant", code) for code, _ in t.plants}
        with conn.transaction():
            conn.execute(
                SET_CONTEXT, (str(tid), "{" + ",".join(map(str, plant_ids.values())) + "}")
            )
            conn.execute(
                "INSERT INTO tenants (id, slug, name) VALUES (%s, %s, %s) "
                "ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name",
                (tid, t.slug, t.name),
            )
            for code, name in t.plants:
                conn.execute(
                    "INSERT INTO plants (id, tenant_id, code, name) VALUES (%s, %s, %s, %s) "
                    "ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name",
                    (plant_ids[code], tid, code, name),
                )
            for u in t.users:
                uid = _id(t.slug, "user", u.email)
                conn.execute(
                    "INSERT INTO users (id, tenant_id, email, employee_id, display_name, "
                    "password_hash, state) VALUES (%s, %s, %s, %s, %s, %s, 'active') "
                    "ON CONFLICT (id) DO UPDATE SET password_hash = EXCLUDED.password_hash, "
                    "employee_id = EXCLUDED.employee_id, display_name = EXCLUDED.display_name, "
                    "state = 'active', failed_attempts = 0, locked_until = NULL",
                    (uid, tid, u.email, u.employee_id, u.display_name, pw_hash),
                )
                for pid in plant_ids.values():
                    conn.execute(
                        "INSERT INTO memberships (tenant_id, user_id, plant_id, roles) "
                        "VALUES (%s, %s, %s, %s) "
                        "ON CONFLICT (user_id, plant_id) DO UPDATE SET roles = EXCLUDED.roles",
                        (tid, uid, pid, u.roles),
                    )
        print(f"seeded tenant '{t.slug}': {len(t.plants)} plant(s), {len(t.users)} user(s)")


def main() -> None:
    settings = get_settings()
    if settings.app_env not in ("local", "test"):
        raise SystemExit(f"refusing to seed demo data in APP_ENV={settings.app_env}")
    password = SeedSettings().seed_password
    check_new_password(password)
    url = settings.migrations_database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    with psycopg.connect(url, autocommit=True) as conn:
        seed(conn, password)
    print("Sign in with the users above and SEED_PASSWORD from your .env (or .env.example).")


if __name__ == "__main__":
    main()
