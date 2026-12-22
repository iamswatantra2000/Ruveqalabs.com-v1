"""Tables owned by the tenancy module."""

import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    ForeignKeyConstraint,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_types import created_at_col, tenant_id_col, updated_at_col, uuid_pk
from app.core.permissions import Role

_KNOWN_ROLES = ", ".join(f"'{r.value}'" for r in Role)


class Tenant(Base):
    """The customer company. `slug` is the workspace address (acme.ruveqalabs.com)."""

    __tablename__ = "tenants"
    __table_args__ = (
        CheckConstraint("slug ~ '^[a-z0-9][a-z0-9-]{1,62}$'", name="slug_format"),
        CheckConstraint("status IN ('active', 'suspended')", name="status_valid"),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    slug: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="active")
    created_at: Mapped[datetime] = created_at_col()
    updated_at: Mapped[datetime] = updated_at_col()


class Plant(Base):
    __tablename__ = "plants"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code"),
        # Target for composite FKs: a child row's plant must belong to the child's tenant.
        UniqueConstraint("tenant_id", "id"),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False
    )
    code: Mapped[str] = mapped_column(Text, nullable=False)  # e.g. MNS
    name: Mapped[str] = mapped_column(Text, nullable=False)
    time_zone: Mapped[str] = mapped_column(Text, nullable=False)  # IANA, e.g. Europe/Berlin
    # One real ID each; code reads the format off it. Null = any format (ADR-015).
    serial_example: Mapped[str | None] = mapped_column(Text)
    staff_id_example: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at_col()
    updated_at: Mapped[datetime] = updated_at_col()


class Membership(Base):
    """User x plant x roles. A user's data access = the plants in their memberships."""

    __tablename__ = "memberships"
    __table_args__ = (
        UniqueConstraint("user_id", "plant_id"),
        ForeignKeyConstraint(["tenant_id", "user_id"], ["users.tenant_id", "users.id"]),
        ForeignKeyConstraint(["tenant_id", "plant_id"], ["plants.tenant_id", "plants.id"]),
        CheckConstraint("cardinality(roles) >= 1", name="roles_not_empty"),
        # Only the fixed roles (core/permissions.py; migrations 0003 and 0022).
        CheckConstraint(f"roles <@ ARRAY[{_KNOWN_ROLES}]::text[]", name="roles_known"),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = tenant_id_col()
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    plant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    roles: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False)
    created_at: Mapped[datetime] = created_at_col()
    updated_at: Mapped[datetime] = updated_at_col()
