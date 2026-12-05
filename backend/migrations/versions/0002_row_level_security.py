"""row-level security on tenant tables + pre-sign-in lookup functions

Every request runs in a transaction that first does
    set_config('app.tenant_id', <uuid>, true), set_config('app.plant_ids', '{<uuid>,...}', true)
(true = SET LOCAL: gone at commit/rollback, so pooled connections never leak a tenant).

Policies (FOR ALL, same USING and WITH CHECK; FORCE so the table owner is bound too):
- tenants:                 id = tenant
- users, memberships:      tenant_id = tenant            (names show across plants)
- plants:                  tenant_id = tenant AND id in plant_ids
- ncrs:                    tenant_id = tenant AND plant_id in plant_ids
- audit_events:            tenant_id = tenant AND (plant_id IS NULL OR plant_id in plant_ids)
No context set -> NULL tenant -> zero rows.

Before sign-in the tenant is unknown, so two SECURITY DEFINER functions owned by the NOLOGIN
role ruveqa_auth_lookup (BYPASSRLS, created at DB init) return a tenant id and nothing else:
- auth_tenant_by_email(email)  -> tenant id of that user, or NULL
- auth_tenant_by_slug(slug)    -> tenant id of that workspace address, or NULL

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-05
"""

from collections.abc import Sequence

from alembic import op
from sqlalchemy.engine import make_url

from app.core.config import get_settings

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

LOOKUP_ROLE = "ruveqa_auth_lookup"

TENANT = "rls_tenant_id()"
IN_PLANTS = "= ANY (rls_plant_ids())"
POLICIES = {
    "tenants": f"id = {TENANT}",
    "users": f"tenant_id = {TENANT}",
    "memberships": f"tenant_id = {TENANT}",
    "plants": f"tenant_id = {TENANT} AND id {IN_PLANTS}",
    "ncrs": f"tenant_id = {TENANT} AND plant_id {IN_PLANTS}",
    "audit_events": f"tenant_id = {TENANT} AND (plant_id IS NULL OR plant_id {IN_PLANTS})",
}


def _app_role() -> str:
    role = make_url(get_settings().database_url).username
    assert role, "DATABASE_URL must name the app role"
    return role


def upgrade() -> None:
    # Context readers. NULLIF: after SET LOCAL ends, the setting reads '' (not NULL) on that
    # connection; '' must mean "no tenant", never a cast error.
    op.execute("""
        CREATE FUNCTION rls_tenant_id() RETURNS uuid
        LANGUAGE sql STABLE PARALLEL SAFE AS
        $$ SELECT NULLIF(current_setting('app.tenant_id', true), '')::uuid $$;

        CREATE FUNCTION rls_plant_ids() RETURNS uuid[]
        LANGUAGE sql STABLE PARALLEL SAFE AS
        $$ SELECT COALESCE(NULLIF(current_setting('app.plant_ids', true), '')::uuid[], '{}') $$;
    """)

    for table, rule in POLICIES.items():
        op.execute(f"""
            ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
            ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
            CREATE POLICY {table}_isolation ON {table}
                FOR ALL USING ({rule}) WITH CHECK ({rule});
        """)

    # Pre-sign-in lookups. search_path pinned so a caller can't shadow users/tenants.
    op.execute(f"""
        CREATE FUNCTION auth_tenant_by_email(p_email text) RETURNS uuid
        LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS
        $$ SELECT tenant_id FROM public.users WHERE email = lower(btrim(p_email)) $$;

        CREATE FUNCTION auth_tenant_by_slug(p_slug text) RETURNS uuid
        LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS
        $$ SELECT id FROM public.tenants WHERE slug = lower(btrim(p_slug)) $$;

        GRANT SELECT (tenant_id, email) ON users TO {LOOKUP_ROLE};
        GRANT SELECT (id, slug) ON tenants TO {LOOKUP_ROLE};
        -- A new owner needs CREATE on the schema; grant it only for the hand-over.
        GRANT CREATE ON SCHEMA public TO {LOOKUP_ROLE};
        ALTER FUNCTION auth_tenant_by_email(text) OWNER TO {LOOKUP_ROLE};
        ALTER FUNCTION auth_tenant_by_slug(text) OWNER TO {LOOKUP_ROLE};
        REVOKE CREATE ON SCHEMA public FROM {LOOKUP_ROLE};

        REVOKE ALL ON FUNCTION auth_tenant_by_email(text) FROM PUBLIC;
        REVOKE ALL ON FUNCTION auth_tenant_by_slug(text) FROM PUBLIC;
        GRANT EXECUTE ON FUNCTION auth_tenant_by_email(text) TO {_app_role()};
        GRANT EXECUTE ON FUNCTION auth_tenant_by_slug(text) TO {_app_role()};
    """)


def downgrade() -> None:
    op.execute(f"""
        DROP FUNCTION auth_tenant_by_email(text);
        DROP FUNCTION auth_tenant_by_slug(text);
        REVOKE SELECT (tenant_id, email) ON users FROM {LOOKUP_ROLE};
        REVOKE SELECT (id, slug) ON tenants FROM {LOOKUP_ROLE};
    """)
    for table in POLICIES:
        op.execute(f"""
            DROP POLICY {table}_isolation ON {table};
            ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY;
            ALTER TABLE {table} DISABLE ROW LEVEL SECURITY;
        """)
    op.execute("DROP FUNCTION rls_tenant_id(); DROP FUNCTION rls_plant_ids();")
