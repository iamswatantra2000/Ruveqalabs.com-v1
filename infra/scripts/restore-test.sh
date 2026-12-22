#!/bin/sh
# Proves a backup can be restored, without touching the live database.
# Restores the newest (or the given) dump into a scratch database, compares row counts of every
# table with the live database, checks RLS is still forced, then drops the scratch database.
# Usage: make restore-test            (newest dump in ~/ruveqalabs-backups/nightly)
#        make restore-test f=<path>   (a given .dump)
set -eu
cd "$(dirname "$0")/../.."

[ -f .env ] && set -a && . ./.env && set +a
DB="${POSTGRES_DB:-ruveqalabs}"
DIR="${BACKUP_DIR:-$HOME/ruveqalabs-backups/nightly}"
SCRATCH="ruveqalabs_restore_check"
FILE="${1:-$(ls -1t "$DIR"/db-*.dump 2>/dev/null | head -1)}"
[ -n "$FILE" ] && [ -f "$FILE" ] || { echo "FAIL no dump found (looked in $DIR)"; exit 1; }

PG=$(docker compose ps -q postgres)
q() { docker exec "$PG" psql -q -U postgres -d "$1" -tAc "$2"; }
counts() {  # exact row count of every table in public, one "table count" per line
  for t in $(q "$1" "select tablename from pg_tables where schemaname='public' order by 1"); do
    printf '%s %s\n' "$t" "$(q "$1" "select count(*) from public.\"$t\"")"
  done
}

echo "Restore check of $(basename "$FILE")"
q postgres "drop database if exists $SCRATCH" > /dev/null 2>&1
q postgres "create database $SCRATCH" > /dev/null
trap 'q postgres "drop database if exists $SCRATCH" > /dev/null' EXIT

start=$(date +%s)
docker exec -i "$PG" pg_restore -U postgres -d "$SCRATCH" --no-owner --role=postgres --exit-on-error < "$FILE"
echo "  ok   restored in $(( $(date +%s) - start )) s"

tables=$(q "$SCRATCH" "select count(*) from pg_tables where schemaname='public'")
echo "  ok   $tables tables"

forced_live=$(q "$DB" "select count(*) from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname='public' and c.relforcerowsecurity")
forced_back=$(q "$SCRATCH" "select count(*) from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname='public' and c.relforcerowsecurity")
[ "$forced_live" = "$forced_back" ] && echo "  ok   forced RLS on $forced_back tables, same as live" \
  || { echo "  FAIL forced RLS on $forced_back tables, live has $forced_live"; exit 1; }

ver_live=$(q "$DB" "select version_num from alembic_version")
ver_back=$(q "$SCRATCH" "select version_num from alembic_version")
echo "  ok   migration $ver_back (live: $ver_live)"

# Row counts: the live database may have moved on since the dump, so differences are reported, not failed,
# unless the restored database is empty.
counts "$DB" > /tmp/ruveqalabs-live-counts.$$
counts "$SCRATCH" > /tmp/ruveqalabs-back-counts.$$
total=$(awk '{s+=$2} END {print s+0}' /tmp/ruveqalabs-back-counts.$$)
[ "$total" -gt 0 ] || { echo "  FAIL restored database has no rows"; exit 1; }
if diff -q /tmp/ruveqalabs-live-counts.$$ /tmp/ruveqalabs-back-counts.$$ > /dev/null; then
  echo "  ok   $total rows, every table matches live"
else
  echo "  note $total rows; tables that changed since the dump (live vs backup):"
  join /tmp/ruveqalabs-live-counts.$$ /tmp/ruveqalabs-back-counts.$$ | awk '$2 != $3 {printf "         %s %s vs %s\n", $1, $2, $3}'
fi
rm -f /tmp/ruveqalabs-*-counts.$$

# Uploaded files: the archive from the same run must unpack whole.
FILES="$(dirname "$FILE")/files-$(basename "$FILE" .dump | sed 's/^db-//').tar.gz"
if [ -f "$FILES" ]; then
  n=$(tar -tzf "$FILES" | wc -l | tr -d ' ') || { echo "  FAIL $(basename "$FILES") is damaged"; exit 1; }
  echo "  ok   $(basename "$FILES") unpacks: $n entries"
else
  echo "  note no files archive next to this dump"
fi
echo "Restore check passed"
