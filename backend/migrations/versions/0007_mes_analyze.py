"""mes_analyze(): refresh planner statistics on the MES tables after a load

A fresh bulk load leaves the planner thinking the tables are empty, and the trace queries then
pick nested loops over full scans (112 s instead of 0.4 s on the week-47 file). The app role
can't ANALYZE tables it doesn't own on Postgres 16 (no MAINTAIN privilege), so the owner exposes
exactly this one statement. pg_stats hides tables with active RLS, so no other tenant's values
become visible.

Revision ID: 0007
Revises: 0006
"""

from collections.abc import Sequence

from alembic import op
from sqlalchemy.engine import make_url

from app.core.config import get_settings

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

MES_TABLES = (
    "production_events",
    "process_parameters",
    "material_consumption",
    "quality_results",
    "equipment_events",
)


def upgrade() -> None:
    app_role = make_url(get_settings().database_url).username
    op.execute(f"""
        CREATE FUNCTION mes_analyze() RETURNS void
        LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
        BEGIN
            ANALYZE {", ".join(MES_TABLES)};
        END $$;
        REVOKE ALL ON FUNCTION mes_analyze() FROM PUBLIC;
        GRANT EXECUTE ON FUNCTION mes_analyze() TO {app_role};
    """)


def downgrade() -> None:
    op.execute("DROP FUNCTION mes_analyze()")
