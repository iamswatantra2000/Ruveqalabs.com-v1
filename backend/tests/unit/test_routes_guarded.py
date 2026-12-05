"""T0.7: every endpoint declares its action (System design §2). Public routes are listed here."""

from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI
from fastapi.dependencies.models import Dependant
from fastapi.routing import APIRoute

from app.core.permissions import Action
from app.main import create_app
from app.modules.identity.service import Actor, require

# Routes that run before sign-in or only touch the caller's own session.
PUBLIC = {
    ("GET", "/health"),
    ("POST", "/auth/sign-in"),
    ("POST", "/auth/sign-out"),
    ("GET", "/auth/me"),
    ("POST", "/waitlist"),  # ruveqalabs.com sign-up; rate-limited per IP
}


def _declared(dep: Dependant) -> list[object]:
    found = []
    marker = getattr(dep.call, "required_action", None)
    if marker is not None:
        found.append(marker)
    for sub in dep.dependencies:
        found.extend(_declared(sub))
    return found


def _endpoints(app: FastAPI) -> list[tuple[str, set[str], Dependant]]:
    """(path, methods, dependant) for every API endpoint. FastAPI 0.165 keeps included routers
    as nested `_IncludedRouter` objects (private API); if that changes, the canary test below
    fails instead of this check silently passing."""
    out = []
    for route in app.routes:
        if isinstance(route, APIRoute):
            out.append((route.path, set(route.methods or ()), route.dependant))
        elif hasattr(route, "effective_route_contexts"):
            for ctx in route.effective_route_contexts():
                out.append((ctx.path, set(ctx.methods or ()), ctx.dependant))
    return out  # docs and openapi.json are plain Starlette routes and are skipped


def _unguarded(app: FastAPI) -> list[tuple[str, str]]:
    return [
        (method, path)
        for path, methods, dependant in _endpoints(app)
        for method in sorted(methods)
        if (method, path) not in PUBLIC and not _declared(dependant)
    ]


def test_the_public_routes_exist() -> None:
    found = {(m, path) for path, methods, _ in _endpoints(create_app()) for m in methods}
    assert found >= PUBLIC


def test_every_route_declares_an_action() -> None:
    assert _unguarded(create_app()) == []


def test_the_check_catches_an_unguarded_route() -> None:
    app = create_app()
    router = APIRouter()

    @router.get("/guarded")
    async def guarded(actor: Annotated[Actor, Depends(require(Action.ASK_MES))]) -> None: ...

    @router.get("/open")
    async def open_route() -> None: ...

    app.include_router(router)
    assert _unguarded(app) == [("GET", "/open")]
