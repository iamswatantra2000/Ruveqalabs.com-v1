"""Rlabs Studio: a station's process, its versions, and the MES engineer (IT) role

Slice 1.1 of docs/plans/rlabs-studio-development-plan.md.

Revision ID: 0022
Revises: 0021
Create Date: 2026-12-22 23:10:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0022"
down_revision: str | None = "0021"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RULE = "tenant_id = rls_tenant_id() AND plant_id = ANY (rls_plant_ids())"

QUALITY_ROLES = (
    "admin",
    "quality_engineer",
    "quality_head",
    "process_engineer",
    "production_supervisor",
    "plant_head",
    "supplier_quality_engineer",
    "auditor",
)


def _roles(roles: tuple[str, ...], tail: str = "") -> None:
    allowed = ", ".join(f"'{r}'" for r in roles)
    op.execute(f"""
        ALTER TABLE memberships DROP CONSTRAINT ck_memberships_roles_known;
        ALTER TABLE memberships ADD CONSTRAINT ck_memberships_roles_known
            CHECK (roles <@ ARRAY[{allowed}]::text[]) {tail};
    """)


def _id() -> sa.Column[object]:
    return sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False)


def _created_at() -> sa.Column[object]:
    return sa.Column(
        "created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
    )


def upgrade() -> None:
    _roles((*QUALITY_ROLES, "mes_engineer"))
    op.create_table(
        "studio_processes",
        _id(),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("line", sa.Text(), nullable=False),
        sa.Column("station", sa.Text(), nullable=False),
        _created_at(),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_studio_processes_tenant_id_plant_id_plants"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_studio_processes")),
        sa.UniqueConstraint("tenant_id", "id", name=op.f("uq_studio_processes_tenant_id_id")),
        sa.UniqueConstraint(
            "tenant_id",
            "plant_id",
            "line",
            "station",
            name=op.f("uq_studio_processes_tenant_id_plant_id_line_station"),
        ),
    )
    op.create_table(
        "studio_versions",
        _id(),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("process_id", sa.UUID(), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("fingerprint", sa.Text(), nullable=False),
        sa.Column("graph", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("file_name", sa.Text(), nullable=False),
        sa.Column("storage_key", sa.Text(), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=False),
        _created_at(),
        sa.CheckConstraint("number >= 0", name=op.f("ck_studio_versions_number")),
        sa.ForeignKeyConstraint(
            ["tenant_id", "created_by"],
            ["users.tenant_id", "users.id"],
            name=op.f("fk_studio_versions_tenant_id_created_by_users"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_studio_versions_tenant_id_plant_id_plants"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "process_id"],
            ["studio_processes.tenant_id", "studio_processes.id"],
            name=op.f("fk_studio_versions_tenant_id_process_id_studio_processes"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_studio_versions")),
        sa.UniqueConstraint(
            "process_id", "fingerprint", name=op.f("uq_studio_versions_process_id_fingerprint")
        ),
        sa.UniqueConstraint("tenant_id", "id", name=op.f("uq_studio_versions_tenant_id_id")),
    )
    for table in ("studio_processes", "studio_versions"):
        op.execute(f"""
            ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
            ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
            CREATE POLICY {table}_isolation ON {table} FOR ALL
                USING ({RULE}) WITH CHECK ({RULE});
        """)
    # A version is never changed or removed after it is saved (ADR-020): the app may only add and
    # read. Same way as audit_events (0001): every role that may insert loses update and delete.
    op.execute("""
        DO $$
        DECLARE app_role text;
        BEGIN
            FOR app_role IN
                SELECT DISTINCT grantee FROM information_schema.role_table_grants
                WHERE table_schema = 'public' AND table_name = 'studio_versions'
                  AND privilege_type = 'INSERT' AND grantee <> current_user
            LOOP
                EXECUTE format('REVOKE UPDATE, DELETE ON studio_versions FROM %I', app_role);
            END LOOP;
        END $$;
    """)


def downgrade() -> None:
    op.drop_table("studio_versions")
    op.drop_table("studio_processes")
    # NOT VALID: people who already hold the new role keep their row; new ones are refused.
    _roles(QUALITY_ROLES, "NOT VALID")
