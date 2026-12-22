"""FastAPI app factory: settings, middleware, module routers, /health."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel
from redis.asyncio import Redis

from app.core.config import Settings, get_settings
from app.core.db import make_engine, make_sessionmaker
from app.core.errors import register_error_handlers
from app.core.logging import configure_logging
from app.core.request_context import RequestContextMiddleware
from app.core.storage import make_store
from app.modules.ask.api import router as ask_router
from app.modules.capability.api import router as capability_router
from app.modules.drift.api import router as drift_router
from app.modules.identity.api import router as identity_router
from app.modules.identity.api import users_router
from app.modules.ingestion.api import router as ingestion_router
from app.modules.masterdata.api import router as plant_settings_router
from app.modules.ncr.api import floor_router
from app.modules.ncr.api import router as ncr_router
from app.modules.pareto.api import router as pareto_router
from app.modules.studio.api import router as studio_router
from app.modules.supplier_quality.api import router as supplier_router
from app.modules.waitlist.api import router as waitlist_router


class Health(BaseModel):
    status: Literal["ok"]
    version: str
    env: str


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.log_level)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        # Shared clients live on app.state; dependencies in core/deps.py hand them out.
        engine = make_engine(settings.database_url)
        app.state.sessions = make_sessionmaker(engine)
        app.state.redis = Redis.from_url(settings.redis_url, decode_responses=True)
        try:
            yield
        finally:
            await app.state.redis.aclose()
            await engine.dispose()

    app = FastAPI(title="Ruveqalabs API", version=settings.app_version, lifespan=lifespan)
    app.state.settings = settings
    app.state.store = make_store(settings)
    app.add_middleware(RequestContextMiddleware)
    register_error_handlers(app)

    @app.get("/health", tags=["ops"])
    def health() -> Health:
        """Liveness: the process is up. Dependency checks (DB, Redis, S3) belong to /ready."""
        return Health(status="ok", version=settings.app_version, env=settings.app_env)

    app.include_router(identity_router)
    app.include_router(users_router)
    app.include_router(ingestion_router)
    app.include_router(plant_settings_router)
    app.include_router(ncr_router)
    app.include_router(floor_router)
    app.include_router(ask_router)
    app.include_router(drift_router)
    app.include_router(supplier_router)
    app.include_router(capability_router)
    app.include_router(pareto_router)
    app.include_router(studio_router)
    app.include_router(waitlist_router)
    return app


app = create_app()
