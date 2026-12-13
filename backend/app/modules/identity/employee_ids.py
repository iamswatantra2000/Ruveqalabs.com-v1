"""Ruveqalabs Employee IDs: the one thing a person types to sign in (ADR-012).

The organization already holds who its people are; Ruveqalabs only issues each of them an
Employee ID. Because it is the whole credential it is generated, never chosen:

    K7Q4-9XWD-M2HT   12 Crockford base32 characters = 60 random bits

It is not the plant badge number (users.employee_id, "QE07"), which is printed on NCRs and in
the audit trail and so can never be a secret.

Stored only as HMAC-SHA256(pepper, normalized ID): high entropy means a fast keyed hash is
enough (like an API token), lookups stay a unique-index hit, and a database dump without the
pepper gives nothing to type. The plain ID is shown once, when it is issued.
"""

import hashlib
import hmac
import re
import secrets

ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"  # Crockford: no I, L, O, U
LENGTH = 12
GROUP = 4
# Read-alikes people type by mistake, mapped the Crockford way.
_ALIASES = str.maketrans({"O": "0", "I": "1", "L": "1"})
_SEPARATORS = re.compile(r"[\s\-_.]+")


def generate() -> str:
    """A new Employee ID, formatted for showing: K7Q4-9XWD-M2HT."""
    return format_id("".join(secrets.choice(ALPHABET) for _ in range(LENGTH)))


def from_bytes(seed: bytes) -> str:
    """A deterministic Employee ID from 8+ bytes (local demo seed and tests only)."""
    n = int.from_bytes(seed[:8], "big")
    chars = []
    for _ in range(LENGTH):
        n, r = divmod(n, len(ALPHABET))
        chars.append(ALPHABET[r])
    return format_id("".join(chars))


def normalize(raw: str) -> str | None:
    """Canonical 12-character form, or None if it can't be an Employee ID. Case, spaces,
    dashes and the read-alikes O/I/L don't matter."""
    value = _SEPARATORS.sub("", raw).upper().translate(_ALIASES)
    if len(value) != LENGTH or any(c not in ALPHABET for c in value):
        return None
    return value


def format_id(value: str) -> str:
    return "-".join(value[i : i + GROUP] for i in range(0, len(value), GROUP))


def digest(normalized: str, pepper: str) -> str:
    """The stored form. `normalized` must come from normalize()."""
    return hmac.new(pepper.encode(), normalized.encode(), hashlib.sha256).hexdigest()


def hint(normalized: str) -> str:
    """Last 4 characters, for admins to tell IDs apart without seeing them."""
    return normalized[-GROUP:]
