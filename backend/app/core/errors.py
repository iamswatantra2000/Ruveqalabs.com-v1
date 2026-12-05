"""Error types and handlers: user message says what happened and how to fix it."""

from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.logging import request_id_var


class AppError(Exception):
    """An expected failure with a plain-words message for the person using the app."""

    def __init__(
        self, status: int, code: str, message: str, detail: dict[str, Any] | None = None
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.detail = detail or {}


def error_body(code: str, message: str, **extra: Any) -> dict[str, Any]:
    return {
        "error": {"code": code, "message": message, "request_id": request_id_var.get(), **extra}
    }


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


async def _app_error(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)
    return JSONResponse(
        status_code=exc.status, content=error_body(exc.code, exc.message, **exc.detail)
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _app_error)
