# database

What lives outside the migration history: database bootstrap and demo data.

## Layout
- `roles/00_roles.sh` — runs once on an empty Postgres (local docker-compose; the same must be done by the
  cloud bootstrap for RDS). Creates:
  - `ruveqa_owner` — owns schema, runs migrations; bound by RLS (tables use FORCE).
  - `ruveqa_app` — runtime role: no superuser, no BYPASSRLS, no DDL.
  - `ruveqa_auth_lookup` — NOLOGIN, BYPASSRLS; owns only the pre-sign-in lookup functions.
  - databases `ruveqalabs` (dev) and `ruveqalabs_test` (wiped by tests); `vector` extension.
- `seeds/demo_brk220/` — fake MES data for the BRK-220 / NCR-MNS-2026-014 case (Line 3, ST20 press, die T-42).

## Rules
- Anything that versions with the schema — tables, **RLS policies**, grants, triggers, partitions,
  Ask-the-MES views — is an Alembic migration in `backend/migrations/versions/`, never a loose SQL file here.
  (A migration is immutable once merged; a loose file that migrations read would silently rewrite history.)
- Every tenant table: `tenant_id NOT NULL`, RLS enabled **and forced**, a policy. `backend/tests/rls`
  discovers tables by their `tenant_id` column and fails if one is unprotected.
- Seeds are fake data only; never real plant or personal data.
