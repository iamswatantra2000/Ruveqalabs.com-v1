"""Seed the demo tenant (BRK-220 / NCR-MNS-2026-014) plus a second tenant for RLS checks.

Usage (from backend/):  uv run python -m scripts.seed_demo_tenant
Idempotent: re-running updates Employee IDs and memberships, never duplicates rows.
Demo Employee IDs are derived from SEED_PASSWORD, so they stay the same across re-runs and are
printed at the end (local only; real IDs are random, see scripts/issue_employee_ids.py).
Fake data only. Runs as the owner role; FORCE RLS binds it too, so each tenant is written
inside its own tenant context.
"""

import hashlib
import uuid
from dataclasses import dataclass

import psycopg
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.config import ROOT_ENV_FILE, get_settings
from app.modules.identity import employee_ids
from scripts.demo_plant import add_settings

NAMESPACE = uuid.UUID("6f1d0c4e-3b52-4c1e-9a77-2f5f0e0b2201")  # stable ids across re-runs


class SeedSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT_ENV_FILE, extra="ignore")
    # Local-only secret the demo Employee IDs are derived from; see .env.example.
    seed_password: str = "brk220-demo-local-only"  # noqa: S105 - local demo default


def _id(*parts: str) -> uuid.UUID:
    return uuid.uuid5(NAMESPACE, "/".join(parts))


@dataclass(frozen=True)
class DemoUser:
    email: str
    employee_id: str | None
    display_name: str
    roles: list[str]
    # False: a new joiner who has no Employee ID yet (the admin's People screen issues one).
    issued: bool = True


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
            # Issues and replaces Employee IDs on the People screen (ADR-012).
            DemoUser("admin@demo.example", "AD01", "Plant admin", ["admin"]),
            # Approves the 8D and closes the NCR (Slice 5); can't approve their own 8D.
            DemoUser("head@demo.example", "QH02", "Quality head", ["quality_head"]),
            # Works in Rlabs Studio, and only there (D-029).
            DemoUser("it@demo.example", "IT03", "MES engineer", ["mes_engineer"]),
            DemoUser("newjoiner@demo.example", "QE11", "New joiner", QE, issued=False),
        ],
    ),
    DemoTenant(
        "other",
        "Other Tenant (fake)",
        [("PUN", "Plant 2")],
        [
            DemoUser("qe@other.example", None, "Quality engineer", QE),
            DemoUser("head@other.example", "QH03", "Quality head", ["quality_head"]),
        ],
    ),
]

SET_CONTEXT = "SELECT set_config('app.tenant_id', %s, true), set_config('app.plant_ids', %s, true)"


def demo_employee_id(secret: str, email: str) -> str:
    return employee_ids.from_bytes(hashlib.sha256(f"{secret}/{email}".encode()).digest())


def seed(conn: psycopg.Connection, secret: str, pepper: str) -> list[tuple[str, str, str]]:
    """Returns (workspace, person, Employee ID) for the printout."""
    issued = []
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
                    "INSERT INTO plants (id, tenant_id, code, name, time_zone) "
                    "VALUES (%s, %s, %s, %s, 'Asia/Kolkata') "
                    "ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name",
                    (plant_ids[code], tid, code, name),
                )
                add_settings(conn, tid, plant_ids[code])
            for u in t.users:
                uid = _id(t.slug, "user", u.email)
                login_id = demo_employee_id(secret, u.email)
                normalized = employee_ids.normalize(login_id)
                assert normalized is not None
                digest = employee_ids.digest(normalized, pepper) if u.issued else None
                hint = employee_ids.hint(normalized) if u.issued else None
                conn.execute(
                    "INSERT INTO users (id, tenant_id, email, employee_id, display_name, "
                    "login_id_hash, login_id_hint, login_id_issued_at, state) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, CASE WHEN %s THEN now() END, 'active') "
                    "ON CONFLICT (id) DO UPDATE SET login_id_hash = EXCLUDED.login_id_hash, "
                    "login_id_hint = EXCLUDED.login_id_hint, "
                    "login_id_issued_at = EXCLUDED.login_id_issued_at, "
                    "employee_id = EXCLUDED.employee_id, display_name = EXCLUDED.display_name, "
                    "state = 'active', failed_attempts = 0, locked_until = NULL",
                    (
                        uid,
                        tid,
                        u.email,
                        u.employee_id,
                        u.display_name,
                        digest,
                        hint,
                        u.issued,
                    ),
                )
                for pid in plant_ids.values():
                    conn.execute(
                        "INSERT INTO memberships (tenant_id, user_id, plant_id, roles) "
                        "VALUES (%s, %s, %s, %s) "
                        "ON CONFLICT (user_id, plant_id) DO UPDATE SET roles = EXCLUDED.roles",
                        (tid, uid, pid, u.roles),
                    )
                if u.issued:
                    issued.append((t.slug, u.display_name, login_id))
        print(f"seeded tenant '{t.slug}': {len(t.plants)} plant(s), {len(t.users)} user(s)")
    return issued


def main() -> None:
    settings = get_settings()
    if settings.app_env not in ("local", "test"):
        raise SystemExit(f"refusing to seed demo data in APP_ENV={settings.app_env}")
    secret = SeedSettings().seed_password
    url = settings.migrations_database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    with psycopg.connect(url, autocommit=True) as conn:
        issued = seed(conn, secret, settings.login_id_pepper)
    print("\nSign in at /sign-in with one of these Employee IDs (fake, local only):")
    for slug, person, login_id in issued:
        print(f"  {login_id}   {person} ({slug})")


if __name__ == "__main__":
    main()
