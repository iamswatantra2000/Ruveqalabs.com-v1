"""FastAPI dependencies for shared clients: settings, DB sessionmaker, Redis, request info."""

import ipaddress
from typing import Annotated

from fastapi import Depends, Request
from redis.asyncio import Redis

from app.core.config import Settings
from app.core.db import Sessions


def get_settings_dep(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


def get_sessions(request: Request) -> Sessions:
    sessions: Sessions = request.app.state.sessions
    return sessions


def get_redis(request: Request) -> "Redis":
    redis: Redis = request.app.state.redis
    return redis


def client_ip(request: Request) -> str | None:
    """A valid IP or None (audit_events.ip is inet; never store junk such as 'testclient').
    Behind the load balancer this becomes the trusted X-Forwarded-For hop (staging task)."""
    host = request.client.host if request.client else None
    try:
        return str(ipaddress.ip_address(host)) if host else None
    except ValueError:
        return None


SettingsDep = Annotated[Settings, Depends(get_settings_dep)]
SessionsDep = Annotated[Sessions, Depends(get_sessions)]
RedisDep = Annotated["Redis", Depends(get_redis)]
ClientIpDep = Annotated[str | None, Depends(client_ip)]
