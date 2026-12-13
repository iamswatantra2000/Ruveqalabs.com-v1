"""employee id sign-in: users.login_id_* columns + auth_tenant_by_login_id()

Sign-in is by a Ruveqalabs-issued Employee ID only (ADR-012). The users table keeps its forced
RLS; before sign-in the tenant is unknown, so one more SECURITY DEFINER lookup owned by the
NOLOGIN ruveqa_auth_lookup role returns the tenant id for a login digest and nothing else.

Revision ID: 0008
Revises: 0007
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.engine import make_url

from app.core.config import get_settings

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

LOOKUP_ROLE = "ruveqa_auth_lookup"


def _app_role() -> str:
    role = make_url(get_settings().database_url).username
    assert role, "DATABASE_URL must name the app role"
    return role


def upgrade() -> None:
    # HMAC-SHA256 hex of the normalized Employee ID; unique across Ruveqalabs, so the ID alone
    # finds the tenant (no workspace field on the sign-in screen).
    op.add_column("users", sa.Column("login_id_hash", sa.Text(), nullable=True))
    op.add_column("users", sa.Column("login_id_hint", sa.Text(), nullable=True))
    op.add_column(
        "users", sa.Column("login_id_issued_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.create_unique_constraint(op.f("uq_users_login_id_hash"), "users", ["login_id_hash"])

    op.execute(f"""
        CREATE FUNCTION auth_tenant_by_login_id(p_hash text) RETURNS uuid
        LANGUAGE sql STABLE SECURITY DEFINER SET search_path = pg_catalog, public AS
        $$ SELECT tenant_id FROM public.users WHERE login_id_hash = p_hash $$;

        GRANT SELECT (login_id_hash) ON users TO {LOOKUP_ROLE};
        GRANT CREATE ON SCHEMA public TO {LOOKUP_ROLE};
        ALTER FUNCTION auth_tenant_by_login_id(text) OWNER TO {LOOKUP_ROLE};
        REVOKE CREATE ON SCHEMA public FROM {LOOKUP_ROLE};

        REVOKE ALL ON FUNCTION auth_tenant_by_login_id(text) FROM PUBLIC;
        GRANT EXECUTE ON FUNCTION auth_tenant_by_login_id(text) TO {_app_role()};
    """)


def downgrade() -> None:
    op.execute(f"""
        DROP FUNCTION auth_tenant_by_login_id(text);
        REVOKE SELECT (login_id_hash) ON users FROM {LOOKUP_ROLE};
    """)
    op.drop_constraint(op.f("uq_users_login_id_hash"), "users", type_="unique")
    op.drop_column("users", "login_id_issued_at")
    op.drop_column("users", "login_id_hint")
    op.drop_column("users", "login_id_hash")
