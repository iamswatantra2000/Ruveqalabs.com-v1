"""Server-side sessions in Redis: laptop 30 min idle / 12 h max (tablet rules arrive with S01i).

Keys
  sess:<sha256(token)>        JSON session, TTL = min(idle window, time left to the hard limit)
  user_sess:<user_id>         set of session keys, for "sign out everywhere"
The cookie holds the raw token; Redis only ever sees its hash, so a Redis dump can't be replayed.
"""

import hashlib
import json
import secrets
import uuid
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta

from redis.asyncio import Redis


@dataclass(frozen=True, slots=True)
class Session:
    user_id: str
    tenant_id: str
    plant_ids: list[str]
    device_type: str  # laptop | tablet
    signed_with: str  # employee_id | pin | sso
    created_at: str  # ISO 8601, UTC
    last_active: str
    # plant id -> role names held there (memberships at sign-in). Role or plant changes must end
    # the user's sessions (delete_all_for_user) so the next sign-in picks them up.
    roles: dict[str, list[str]] = field(default_factory=dict)

    @property
    def user_uuid(self) -> uuid.UUID:
        return uuid.UUID(self.user_id)

    @property
    def tenant_uuid(self) -> uuid.UUID:
        return uuid.UUID(self.tenant_id)

    @property
    def plant_uuids(self) -> tuple[uuid.UUID, ...]:
        return tuple(uuid.UUID(p) for p in self.plant_ids)


def _key(token: str) -> str:
    return "sess:" + hashlib.sha256(token.encode()).hexdigest()


def _user_key(user_id: str) -> str:
    return f"user_sess:{user_id}"


class SessionStore:
    def __init__(self, redis: Redis, idle: timedelta, max_age: timedelta) -> None:
        self.redis = redis
        self.idle = idle
        self.max_age = max_age

    def _ttl(self, created_at: datetime, now: datetime) -> int:
        left = self.max_age - (now - created_at)
        return max(0, int(min(self.idle, left).total_seconds()))

    async def create(
        self,
        *,
        user_id: uuid.UUID,
        tenant_id: uuid.UUID,
        roles: dict[uuid.UUID, list[str]],
        device_type: str = "laptop",
        signed_with: str = "employee_id",
    ) -> str:
        token = secrets.token_urlsafe(32)
        now = datetime.now(UTC)
        session = Session(
            user_id=str(user_id),
            tenant_id=str(tenant_id),
            plant_ids=sorted(str(p) for p in roles),
            device_type=device_type,
            signed_with=signed_with,
            created_at=now.isoformat(),
            last_active=now.isoformat(),
            roles={str(p): list(r) for p, r in roles.items()},
        )
        key = _key(token)
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.set(key, json.dumps(asdict(session)), ex=self._ttl(now, now))
            pipe.sadd(_user_key(session.user_id), key)
            pipe.expire(_user_key(session.user_id), int(self.max_age.total_seconds()))
            await pipe.execute()
        return token

    async def get(self, token: str) -> Session | None:
        """Valid session or None. Each use slides the idle window, never past the hard limit."""
        key = _key(token)
        raw = await self.redis.get(key)
        if raw is None:
            return None
        data = json.loads(raw)
        now = datetime.now(UTC)
        ttl = self._ttl(datetime.fromisoformat(data["created_at"]), now)
        if ttl <= 0:
            await self._delete(key, data["user_id"])
            return None
        data["last_active"] = now.isoformat()
        await self.redis.set(key, json.dumps(data), ex=ttl)
        return Session(**data)

    async def delete(self, token: str) -> None:
        key = _key(token)
        raw = await self.redis.get(key)
        if raw is not None:
            await self._delete(key, json.loads(raw)["user_id"])

    async def delete_all_for_user(self, user_id: uuid.UUID) -> int:
        """Sign out everywhere. Returns how many sessions ended."""
        user_key = _user_key(str(user_id))
        keys = list(await self.redis.smembers(user_key))
        if keys:
            await self.redis.delete(*keys)
        await self.redis.delete(user_key)
        return len(keys)

    async def _delete(self, key: str, user_id: str) -> None:
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.delete(key)
            pipe.srem(_user_key(user_id), key)
            await pipe.execute()
