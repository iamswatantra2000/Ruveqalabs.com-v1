"""Error types and handlers: user message says what happened and how to fix it."""

from typing import Any


def internal_error_body(request_id: str) -> dict[str, Any]:
    """Body for an unexpected failure: plain message for the user, request ID for support."""
    return {
        "error": {
            "code": "internal_error",
            "message": "Something went wrong on our side. Try again; if it keeps happening, "
            "share this request ID with support.",
            "request_id": request_id,
        }
    }
