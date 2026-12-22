# Runbook: Restore from backup

**When to use:** the live database or uploaded files are lost or damaged (bad migration, deleted rows,
broken Docker volume, new Mac). Also once a month as a drill: `make restore-test`.

**What exists:** every night at 02:30 launchd runs `~/ruveqalabs-backups/bin/backup.sh` (from
`infra/scripts/backup.sh`; if the Mac was asleep, it runs on wake). It writes to
`~/ruveqalabs-backups/nightly/`, keeping the newest 14 of each:
- `db-YYYYMMDD-HHMM.dump`: the whole `ruveqalabs` database (pg_dump custom format)
- `files-YYYYMMDD-HHMM.tar.gz`: the S3 volume (uploaded MES files, NCR photos, generated 8D forms)

The log is `nightly/backup.log`; the watcher warns if the newest dump is over 26 hours old.
Older one-off dumps taken before migrations are in `~/ruveqalabs-backups/*.dump` and `db/`.

## Steps

1. **Prove the backup first** (touches nothing live):
   `make restore-test` (newest) or `make restore-test f=~/ruveqalabs-backups/nightly/db-….dump`.
   It must end with `Restore check passed`.
2. **Take a dump of the current state anyway**, even if broken: `make backup`. You may need it.
3. **Stop the API** (Ctrl-C in its terminal, or `kill` the uvicorn PID on :8010) so nothing writes.
4. **Restore the database** (replace `<dump>`):
   ```sh
   PG=$(docker compose ps -q postgres)
   docker exec "$PG" psql -U postgres -c "DROP DATABASE ruveqalabs WITH (FORCE)"
   docker exec "$PG" psql -U postgres -c "CREATE DATABASE ruveqalabs OWNER ruveqa_owner"
   docker exec -i "$PG" pg_restore -U postgres -d ruveqalabs --exit-on-error < <dump>
   ```
5. **Restore the files** only if they are lost too:
   ```sh
   docker compose stop s3
   docker run --rm -v ruveqalabs_s3data:/data -v ~/ruveqalabs-backups/nightly:/b:ro alpine:3.20 \
     sh -c 'cd /data && rm -rf ./* && tar -xzf /b/files-<stamp>.tar.gz'
   docker compose up -d --wait s3
   ```
6. **Start the API** from the live worktree (`~/ruveqalabs-backups/live`): `make api`.

## Verify

- `make check` passes (health, pgvector, app role without BYPASSRLS).
- `curl -s http://127.0.0.1:8010/api/health` returns 200.
- Sign in with a demo Employee ID and open an NCR that has an attachment.
- `docker exec "$PG" psql -U postgres -d ruveqalabs -tAc "select version_num from alembic_version"`
  matches the migration the live code expects.

## Rollback

Restore the dump you took in step 2 with the same steps.

**Measured (22 Dec 2026):** 7 MB dump restores in 3 s; 31 tables, 481,066 rows, forced RLS on 29.
