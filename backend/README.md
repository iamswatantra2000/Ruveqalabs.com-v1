# backend

FastAPI on Python 3.12 — a modular monolith with 16 modules plus queue workers.

## Layout
- `app/main.py` — app factory, router registration.
- `app/core/` — config, db (engine, tenant-scoped transactions), tenancy context, security, permissions, logging, errors.
- `app/modules/<module>/` — `api.py` (routes) · `service.py` (the module's public interface) · `repository.py` (its SQL) · `models.py` (its tables) · `schemas.py` (Pydantic I/O) · `tests/`.
- `app/workers/` — Redis queue workers: `imports`, `investigations`, `ai_drafts` (separate processes).
- `migrations/` — Alembic; the only way schema reaches a database. Applies SQL from `../database/`.
- `tests/` — cross-module suites: `unit`, `integration` (real Postgres), `rls` (tenant isolation).
- `scripts/` — `seed_demo_tenant.py` (BRK-220 / NCR-MNS-2026-014 demo).

## Run

```bash
make api        # http://127.0.0.1:8010/health  (uv-managed Python 3.12, JSON logs)
make api-test   # pytest
make lint       # ruff + mypy --strict
```

Every request gets an `X-Request-ID` (a caller's safe ID is kept, otherwise one is minted); it is on
every log line and on 500 responses, so a user's error can be found in the logs.

## Sign in by hand

```bash
make up && make migrate && make seed
make api   # set SESSION_COOKIE_SECURE=false in .env to test over plain http
curl -c jar -H 'content-type: application/json' \
  -d '{"identifier":"qe@demo.example","password":"<SEED_PASSWORD>"}' localhost:8010/auth/sign-in
curl -b jar localhost:8010/auth/me
```

Employee IDs sign in with `{"identifier":"OP29","workspace":"demo",...}`. Sessions live in Redis
(`sess:<sha256(token)>`, 30 min idle, 12 h max); the cookie `rq_session` holds only a random token.
Five wrong passwords lock the account for 15 minutes. Every attempt writes an audit event.

## Permissions

`app/core/permissions.py` is the fixed role map: 8 roles × 12 actions, copied from the spec's
permissions matrix (Application workflow §13); `tests/unit/test_permissions.py` pins every cell.
Roles are held per plant (memberships) and copied into the session at sign-in.

```python
from app.modules.identity.service import Actor, require


@router.post("/ncrs")
async def create(body: NcrIn, actor: Annotated[Actor, Depends(require(Action.RAISE_NCR))]):
    actor.check_plant(body.plant_id)  # rights are per plant
```

No session → 401 `not_signed_in`; no right → 403 `forbidden`. Every route outside `/health` and
`/auth/*` must declare an action, or `tests/unit/test_routes_guarded.py` fails. `/auth/me` lists
each plant's roles and actions so the UI can hide buttons; the API still checks every request.
A role or plant change must end the user's sessions so the next sign-in picks it up.

## Rules
1. A module owns its tables. Other modules import only its `service`, never its `repository` or `models`.
2. No raw SQL outside `repository.py`; every query runs in a tenant-scoped transaction
   (`SET LOCAL app.tenant_id`, `SET LOCAL app.plant_ids`).
3. Runtime connects as the app role (no `BYPASSRLS`); migrations run as the owner role.
4. NCR state machine (`ncr`) and the permission map (`core/permissions.py`) are the only places that decide transitions and access.
5. Every write calls the `audit` service. All LLM calls go through `ai_gateway`.
6. snake_case; story IDs in commit messages (`US-10: …`).
