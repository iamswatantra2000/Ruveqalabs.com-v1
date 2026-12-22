"""Request context middleware: request ID, X-Request-ID header, access log, unhandled errors."""

import json
import logging
import re
import time
import uuid

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.alerts import report_error
from app.core.errors import internal_error_body
from app.core.logging import request_id_var

REQUEST_ID_HEADER = b"x-request-id"
# Accept a caller's request ID only if it is short and safe to log; otherwise mint one.
_SAFE_REQUEST_ID = re.compile(r"^[A-Za-z0-9._-]{1,64}$")

access_log = logging.getLogger("ruveqalabs.access")
error_log = logging.getLogger("ruveqalabs.errors")


class RequestContextMiddleware:
    """Pure ASGI middleware (keeps contextvars intact for the whole request).

    Outermost app middleware, so it also turns unhandled exceptions into a JSON 500 that
    carries the request ID; Starlette's own 500 handler runs outside it and would lose the ID.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        incoming = dict(scope["headers"]).get(REQUEST_ID_HEADER, b"").decode("latin-1")
        rid = incoming if _SAFE_REQUEST_ID.match(incoming) else uuid.uuid4().hex
        token = request_id_var.set(rid)
        start = time.perf_counter()
        status = 500
        response_started = False

        async def send_with_id(message: Message) -> None:
            nonlocal status, response_started
            if message["type"] == "http.response.start":
                status = message["status"]
                response_started = True
                message["headers"] = [
                    *message.get("headers", []),
                    (REQUEST_ID_HEADER, rid.encode()),
                ]
            await send(message)

        try:
            await self.app(scope, receive, send_with_id)
        except Exception as exc:
            error_log.exception("unhandled error", extra={"path": scope["path"]})
            report_error(exc, scope["path"], rid)
            if response_started:
                raise  # headers already sent; nothing safe left to do but let the server close it
            body = json.dumps(internal_error_body(rid)).encode()
            await send_with_id(
                {
                    "type": "http.response.start",
                    "status": 500,
                    "headers": [
                        (b"content-type", b"application/json"),
                        (b"content-length", str(len(body)).encode()),
                    ],
                }
            )
            await send({"type": "http.response.body", "body": body})
        finally:
            access_log.info(
                "request",
                extra={
                    "method": scope["method"],
                    "path": scope["path"],
                    "status": status,
                    "duration_ms": round((time.perf_counter() - start) * 1000, 1),
                },
            )
            request_id_var.reset(token)
