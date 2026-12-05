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

## Rules
1. A module owns its tables. Other modules import only its `service`, never its `repository` or `models`.
2. No raw SQL outside `repository.py`; every query runs in a tenant-scoped transaction
   (`SET LOCAL app.tenant_id`, `SET LOCAL app.plant_ids`).
3. Runtime connects as the app role (no `BYPASSRLS`); migrations run as the owner role.
4. NCR state machine (`ncr`) and the permission map (`core/permissions.py`) are the only places that decide transitions and access.
5. Every write calls the `audit` service. All LLM calls go through `ai_gateway`.
6. snake_case; story IDs in commit messages (`US-10: …`).
