"""Issue Ruveqalabs Employee IDs for an organization's people (ADR-012).

The organization's people are already in Ruveqalabs (users + memberships, loaded at onboarding).
This gives each active person without an Employee ID a new random one, records it in the audit
trail, and writes the plain IDs to a CSV for the organization's admin to hand out. Ruveqalabs
keeps only the HMAC; the CSV is the only copy, so hand it over and delete it.

Usage (from backend/):
    uv run python -m scripts.issue_employee_ids --workspace demo --out ids.csv
    uv run python -m scripts.issue_employee_ids --workspace demo --out ids.csv --replace-all
Runs as the owner role; FORCE RLS binds it too, so it works inside the tenant's own context.
"""

import argparse
import csv
import json
from pathlib import Path

import psycopg

from app.core.config import get_settings
from app.modules.identity import employee_ids

SET_CONTEXT = (
    "SELECT set_config('app.tenant_id', %s, true), set_config('app.plant_ids', '{}', true)"
)


def issue(
    conn: psycopg.Connection, workspace: str, pepper: str, *, replace_all: bool
) -> list[tuple[str, str, str]]:
    with conn.transaction():
        tid = conn.execute("SELECT auth_tenant_by_slug(%s)", (workspace,)).fetchone()
        if not tid or tid[0] is None:
            raise SystemExit(f"no workspace '{workspace}'")
        tenant_id = tid[0]
        conn.execute(SET_CONTEXT, (str(tenant_id),))
        rows = conn.execute(
            "SELECT id, display_name, coalesce(employee_id, email, '') FROM users "
            "WHERE state NOT IN ('suspended', 'deactivated') "
            "AND (%s OR login_id_hash IS NULL) ORDER BY display_name",
            (replace_all,),
        ).fetchall()
        out = []
        for user_id, name, badge in rows:
            plain = employee_ids.generate()
            normalized = employee_ids.normalize(plain)
            assert normalized is not None
            hint = employee_ids.hint(normalized)
            conn.execute(
                "UPDATE users SET login_id_hash = %s, login_id_hint = %s, "
                "login_id_issued_at = now(), updated_at = now() WHERE id = %s",
                (employee_ids.digest(normalized, pepper), hint, user_id),
            )
            conn.execute(
                "INSERT INTO audit_events (tenant_id, actor_type, action, entity_type, "
                "entity_id, data) VALUES (%s, 'system', 'auth.employee_id.issued', 'user', %s, "
                "%s)",
                (tenant_id, user_id, json.dumps({"hint": hint, "by": "issue_employee_ids"})),
            )
            out.append((name, badge, plain))
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workspace", required=True, help="tenant slug, e.g. demo")
    parser.add_argument("--out", required=True, type=Path, help="CSV to write the plain IDs to")
    parser.add_argument(
        "--replace-all", action="store_true", help="replace every ID, not only missing ones"
    )
    args = parser.parse_args()
    if args.out.exists():
        raise SystemExit(f"{args.out} exists; refusing to overwrite a list of IDs")
    settings = get_settings()
    url = settings.migrations_database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    with psycopg.connect(url) as conn:
        issued = issue(conn, args.workspace, settings.login_id_pepper, replace_all=args.replace_all)
    with args.out.open("x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "badge_or_email", "employee_id"])
        writer.writerows(issued)
    print(f"issued {len(issued)} Employee ID(s) in '{args.workspace}' -> {args.out}")
    print("Sessions opened with a replaced ID run until they end (30 min idle, 12 h max).")


if __name__ == "__main__":
    main()
