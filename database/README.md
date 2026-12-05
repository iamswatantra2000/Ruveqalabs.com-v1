# database

SQL sources that migrations apply. Nothing here runs on its own: `backend/migrations` is the only path into a database.

## Layout
- `roles/` — owner role (migrations) and app role (runtime, **no BYPASSRLS**).
- `rls/` — one policy file per module's tables: `ENABLE` + `FORCE ROW LEVEL SECURITY`, policies on
  `current_setting('app.tenant_id')` and `app.plant_ids`.
- `partitions/` — monthly partition helpers for the 7 MES tables.
- `views/ask/` — read-only semantic views used by Ask the MES (the only thing its SQL may query).
- `seeds/demo_brk220/` — fake MES data for the BRK-220 / NCR-MNS-2026-014 case (Line 3, ST20 press, die T-42).

## Rules
- Every tenant table: `tenant_id NOT NULL`, RLS enabled and forced, and an isolation test in `backend/tests/rls/`.
- Seeds are fake data only; never real plant or personal data.
