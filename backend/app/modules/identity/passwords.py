"""Password rules (15-64 chars, breached-list check) and Argon2 hashing."""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

# argon2-cffi defaults = RFC 9106 low-memory profile (Argon2id).
_hasher = PasswordHasher()

# Verified against when the identifier is unknown, so a miss costs the same time as a hit.
_DUMMY_HASH = _hasher.hash("timing-equaliser-not-a-real-password")

MIN_LENGTH = 15  # the password is the only factor on laptops (Auth tab §5)
MAX_LENGTH = 64


class PasswordRuleError(ValueError):
    """A new password breaks a rule; the message says how to fix it."""


def check_new_password(password: str) -> None:
    """Rules for setting a password. No composition rules, no rotation (NIST SP 800-63B).
    The breached-password list check arrives with invite acceptance."""
    if len(password) < MIN_LENGTH:
        raise PasswordRuleError(f"Use at least {MIN_LENGTH} characters. A short sentence works.")
    if len(password) > MAX_LENGTH:
        raise PasswordRuleError(f"Use at most {MAX_LENGTH} characters.")


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password_hash: str | None, password: str) -> bool:
    """Constant-ish time: with no hash (unknown user, or no password set) still runs Argon2."""
    try:
        return _hasher.verify(password_hash or _DUMMY_HASH, password) and password_hash is not None
    except (VerificationError, InvalidHashError):
        return False


def needs_rehash(password_hash: str) -> bool:
    return _hasher.check_needs_rehash(password_hash)
