# Runbook: Offboard a tenant (a client leaves)

**When to use:** a client ends the pilot or contract and asks for their data back and/or deleted.

**Rule:** deleting a client's data is permanent and is done only on Swatantra's written yes, after
the client has their export. **Today there is no script for this;** it is done by hand as below.

## Steps

1. Agree with the client in writing: export wanted? deletion date?
2. **Sign-in off first:** with the tenant context set, `UPDATE users SET state = 'deactivated'
   WHERE tenant_id = '<id>'`, so no one can sign in or upload more.
3. **Export** (their own data only): from the app, download the NCR list, 8D forms and lists the
   client needs. For a full copy (`pg_dump` cannot take one tenant alone),
   export per table with `\copy (SELECT * FROM <table> WHERE tenant_id = '<id>') TO '<file>.csv' CSV HEADER`
   and zip the files plus their uploaded files from S3 (prefix `<tenant_id>/`).
4. Hand the export over by a private channel.
5. Backup: `make backup` (the last copy that holds them; it ages out after 14 nights).
6. **Delete**, as the owner role with the tenant context set, every tenant table
   `DELETE FROM <table> WHERE tenant_id = '<id>'` (children before parents), then the `tenants` row;
   delete the S3 prefix `<tenant_id>/`.
7. Record it: date, who approved, what was exported, in `founders-arena/decisions.md`.

## Verify

- `SELECT count(*) FROM <each tenant table> WHERE tenant_id = '<id>'` is 0 for all.
- No object under the S3 prefix.
- Other tenants still sign in and see their data.

## Rollback

Only before the 14 nightly backups have rotated past the deletion: restore the tenant's rows from
a nightly dump into a scratch database (`make restore-test` shows how) and copy them back.
