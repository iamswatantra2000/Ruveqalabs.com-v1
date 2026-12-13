"""Tables owned by the identity module."""

import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_types import created_at_col, updated_at_col, uuid_pk

USER_STATES = ("invited", "pending_activation", "active", "locked", "suspended", "deactivated")


class User(Base):
    """One person per tenant. Never deleted: names stay on NCRs, 8Ds and audit events."""

    __tablename__ = "users"
    __table_args__ = (
        # Email is unique across Ruveqalabs (it finds the tenant on its own); employee ID only
        # within a tenant (IDs like OP29 repeat across companies).
        UniqueConstraint("email"),
        UniqueConstraint("tenant_id", "employee_id"),
        UniqueConstraint("tenant_id", "id"),  # target for composite FKs
        UniqueConstraint("login_id_hash"),  # the Employee ID alone finds the tenant (ADR-012)
        CheckConstraint("email IS NOT NULL OR employee_id IS NOT NULL", name="has_identifier"),
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        CheckConstraint(f"state IN {USER_STATES}", name="state_valid"),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False
    )
    email: Mapped[str | None] = mapped_column(Text)
    employee_id: Mapped[str | None] = mapped_column(Text)
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    password_hash: Mapped[str | None] = mapped_column(Text)  # Argon2 (T0.6)
    pin_hash: Mapped[str | None] = mapped_column(Text)  # only for floor-tablet users
    # Ruveqalabs Employee ID, the sign-in credential (identity/employee_ids.py): HMAC only.
    login_id_hash: Mapped[str | None] = mapped_column(Text)
    login_id_hint: Mapped[str | None] = mapped_column(Text)
    login_id_issued_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    state: Mapped[str] = mapped_column(Text, nullable=False, server_default="invited")
    failed_attempts: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = created_at_col()
    updated_at: Mapped[datetime] = updated_at_col()
