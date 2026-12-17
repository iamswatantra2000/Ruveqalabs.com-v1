"""Pydantic request/response models for the identity module."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class SignInRequest(BaseModel):
    # The Ruveqalabs Employee ID, e.g. "K7Q4-9XWD-M2HT" (ADR-012). Case, spaces and dashes are
    # ignored; the bound keeps junk out of the normalizer.
    employee_id: str = Field(min_length=1, max_length=64)


class IssuedEmployeeId(BaseModel):
    """Shown once to the admin who issued it; Ruveqalabs keeps only an HMAC."""

    user_id: uuid.UUID
    employee_id: str
    hint: str
    issued_at: datetime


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
    time_zone: str
    roles: list[str]
    # action -> "do" | "view", only the actions the user's roles reach in this plant.
    # For showing or hiding buttons; the API checks again on every request.
    permissions: dict[str, Literal["do", "view"]]


class SessionOut(BaseModel):
    device_type: str
    signed_with: str
    created_at: datetime


class Me(BaseModel):
    user: UserOut
    tenant: TenantOut
    plants: list[PlantOut]
    session: SessionOut


class PersonPlant(BaseModel):
    plant_id: uuid.UUID
    plant_code: str
    roles: list[str]


class PersonOut(BaseModel):
    """A person on the admin's Employee ID screen. Never the ID itself: only its last 4."""

    id: uuid.UUID
    display_name: str
    email: str | None
    employee_id: str | None  # the company badge number, not the sign-in ID
    state: str
    plants: list[PersonPlant]  # only plants the viewer manages
    login_id_hint: str | None
    login_id_issued_at: datetime | None


class PeopleOut(BaseModel):
    items: list[PersonOut]
