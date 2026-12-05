"""Pydantic request/response models for the ncr module."""

import uuid
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=200)]


class NcrCreate(BaseModel):
    """Slice 0 stub of the NCR form: plant and title. Customer, part, defect code and serials
    arrive with the full form (Flow B)."""

    plant_id: uuid.UUID
    title: Title


class NcrOut(BaseModel):
    id: uuid.UUID
    number: str
    title: str
    status: str
    plant_id: uuid.UUID
    plant_code: str
    created_by: uuid.UUID
    created_at: datetime


class NcrList(BaseModel):
    items: list[NcrOut]
    limit: int = Field(description="Newest first; at most this many.")
