# Runbook: Onboard a tenant (a new client organization)

**When to use:** a client signs up for a pilot and needs their own workspace.

**Before any real client data (Elena's gate, D-015):** the gate must be passed, and Swatantra must
have decided where client data is hosted. Until then only fake or demo data goes in.

**Today there is no onboarding screen or script for a real tenant.** `scripts/seed_demo_tenant.py`
shows the exact inserts (tenant, plants, users, memberships). Onboarding is done by hand as below;
turning it into a script is open work.

## Steps

1. From the client: organization name, a short slug (e.g. `acme-pune`), each plant (code, name,
   time zone), and each person (name, work email, role, plants).
2. Backup first: `make backup`.
3. As the owner role, in one transaction, with the tenant context set (FORCE RLS binds the owner too):
   ```sql
   BEGIN;
   SELECT set_config('app.tenant_id', '<new uuid>', true), set_config('app.plant_ids', '{}', true);
   INSERT INTO tenants (id, slug, name) VALUES ('<new uuid>', '<slug>', '<name>');
   INSERT INTO plants (id, tenant_id, code, name, time_zone) VALUES (...);
   INSERT INTO users (id, tenant_id, email, display_name, ...) VALUES (...);
   INSERT INTO memberships (tenant_id, user_id, plant_id, roles) VALUES (...);
   COMMIT;
   ```
   Copy column lists from `seed_demo_tenant.py`; it is kept in step with the migrations.
4. Issue Employee IDs: `cd backend && uv run python -m scripts.issue_employee_ids --workspace <slug> --out ~/Desktop/<slug>-ids.csv`.
5. Give the CSV to the client's admin by a private channel, then delete it (it is the only copy;
   Ruveqalabs keeps only the HMAC).
6. Set plant settings (shifts, defect codes) in the app as the client admin.

## Verify

- One person signs in with their Employee ID and sees only their plants.
- `backend/tests/rls` still passes; a demo user cannot see the new tenant.

## Rollback

Before any real data is uploaded: delete the tenant as in `offboard-tenant.md`.
