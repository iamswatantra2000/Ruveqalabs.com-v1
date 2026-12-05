"""Pydantic request/response models for the waitlist module."""

import re
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, StringConstraints

# Deliberately loose: one @, a dot in the domain, no spaces. The real check is the email we send.
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s.]{2,}$")


def _email(value: str) -> str:
    if not _EMAIL.match(value):
        raise ValueError("Enter an email like name@company.com.")
    return value


Email = Annotated[
    str,
    StringConstraints(strip_whitespace=True, to_lower=True, min_length=3, max_length=254),
    AfterValidator(_email),
]
Role = Literal[
    "quality_engineer",
    "quality_head",
    "plant_head",
    "process_engineer",
    "supplier_quality",
    "other",
]


class WaitlistJoin(BaseModel):
    email: Email
    role: Role


class WaitlistOut(BaseModel):
    ticket: str  # e.g. WL-2026-0148
    position: int
    already_joined: bool
