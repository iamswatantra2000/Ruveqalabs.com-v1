"""FastAPI app factory: settings, middleware, module routers, /health."""

from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.request_context import RequestContextMiddleware


class Health(BaseModel):
    status: Literal["ok"]
    version: str
    env: str


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(title="Ruveqalabs API", version=settings.app_version)
    app.add_middleware(RequestContextMiddleware)

    @app.get("/health", tags=["ops"])
    def health() -> Health:
        """Liveness: the process is up. Dependency checks (DB, Redis, S3) belong to /ready."""
        return Health(status="ok", version=settings.app_version, env=settings.app_env)

    return app


app = create_app()
