# Ruveqalabs v1 — 8D/CAPA Copilot

AI-native manufacturing quality SaaS: NCR → investigation → cited 8D draft → approval → CAPA, on the plant's own MES data.

Source of truth: the spec doc "Ruveqalabs Platform — Product & Flow Documentation" (tabs 01–15).
Key tabs: 10 System design · 12 Design system (Signal) · 13 Development phase · 14 Auth system · 15 Deployment phase.

## Layout

| Folder | What lives there |
| --- | --- |
| `frontend/` | Next.js (App Router) + TypeScript + Tailwind, themed from Signal tokens |
| `backend/` | FastAPI modular monolith (16 modules), workers, Alembic migrations |
| `design-system/` | Signal tokens (DTCG 2025.10) and the build that exports CSS variables + Tailwind theme |
| `database/` | SQL sources for RLS policies, roles, partitions, Ask-the-MES views and demo seeds |
| `infra/` | Dockerfiles and Terraform (AWS Mumbai, staging + prod) |
| `evals/` | AI eval set and runner |
| `tests/e2e/` | Playwright capstone test across the whole stack |
| `docs/` | ADRs, runbooks, API docs, retros |

## Rules that hold everywhere

1. Each backend module owns its tables; other modules call its service, never its tables.
2. Every tenant table has `tenant_id`, RLS enabled **and forced**; the app role has no `BYPASSRLS`.
3. Every write is audited (`audit_events`, actor = user / AI / system).
4. No numbers from the LLM: analytics code computes numbers, AI drafts words with citations.
5. UI uses Signal **semantic** tokens only; iris (violet) is AI-only; status colours mean status.

## Local development (from Slice 0)

```bash
cp .env.example .env   # optional: compose has local defaults
make up                # Postgres 16 + pgvector :55432, Redis :6379, S3 (SeaweedFS) :8333
make check             # health, pgvector, app role without BYPASSRLS, bucket + S3 auth
```

`make reset` deletes local data volumes (the DB roles are recreated on the next `make up`).

Status: Slice 0 in progress — T0.2 local stack done.
