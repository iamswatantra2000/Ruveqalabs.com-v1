"""Pydantic request/response models for the identity module."""

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class SignInRequest(BaseModel):
    # One field for email or employee ID (Auth tab: identifier-first).
    identifier: str = Field(min_length=1, max_length=254)
    # Upper bound keeps Argon2 work per request bounded.
    password: str = Field(min_length=1, max_length=256)
    # Workspace address slug ("acme" for acme.ruveqalabs.com); needed for employee IDs.
    workspace: str | None = Field(default=None, max_length=63)


class UserOut(BaseModel):
    id: uuid.UUID
    display_name: str
    email: str | None
    employee_id: str | None


class TenantOut(BaseModel):
    id: uuid.UUID
    slug: str
    name: str


class PlantOut(BaseModel):
    id: uuid.UUID
    code: str
    name: str


class SessionOut(BaseModel):
    device_type: str
    signed_with: str
    created_at: datetime


class Me(BaseModel):
    user: UserOut
    tenant: TenantOut
    plants: list[PlantOut]
    session: SessionOut
