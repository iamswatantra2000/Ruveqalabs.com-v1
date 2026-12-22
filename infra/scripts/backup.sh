#!/bin/sh
# Nightly backup of the live data on this Mac: the Postgres database and the uploaded files (S3 volume).
# Runs from launchd (infra/launchd/com.ruveqalabs.backup.plist) or by hand: `make backup`.
# The live database's name comes from POSTGRES_DB (default ruveqalabs).
# Writes to $BACKUP_DIR (default ~/ruveqalabs-backups/nightly), keeps the newest $KEEP of each kind.
# The dump runs inside the Postgres container, because the host pg_dump is older than the server.
# Self-contained on purpose: launchd may not read ~/Desktop (macOS privacy), so `make backup-install`
# copies this file to ~/ruveqalabs-backups/bin/ and it finds the containers by their compose labels.
set -eu

DB="${POSTGRES_DB:-ruveqalabs}"
DIR="${BACKUP_DIR:-$HOME/ruveqalabs-backups/nightly}"
KEEP="${KEEP:-14}"
PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"   # launchd starts with a bare PATH
STAMP=$(date +%Y%m%d-%H%M)

mkdir -p "$DIR"
log() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$1" | tee -a "$DIR/backup.log"; }

svc() { docker ps -q -f label=com.docker.compose.project=ruveqalabs -f label=com.docker.compose.service="$1"; }
PG=$(svc postgres)
[ -n "$PG" ] || { log "FAIL postgres container is not running; nothing backed up"; exit 1; }

# 1. Database: custom-format dump, written to a temp name and renamed only when complete.
docker exec "$PG" pg_dump -U postgres -Fc "$DB" > "$DIR/.db-$STAMP.dump.part"
docker exec -i "$PG" pg_restore --list < "$DIR/.db-$STAMP.dump.part" > /dev/null \
  || { log "FAIL dump of $DB is not readable"; rm -f "$DIR/.db-$STAMP.dump.part"; exit 1; }
mv "$DIR/.db-$STAMP.dump.part" "$DIR/db-$STAMP.dump"

# 2. Uploaded files: tar of the S3 volume, read-only mount.
VOL="$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/data"}}{{.Name}}{{end}}{{end}}' "$(svc s3)")"
docker run --rm -v "$VOL":/data:ro alpine:3.20 tar -czf - -C /data . > "$DIR/.files-$STAMP.tar.gz.part"
mv "$DIR/.files-$STAMP.tar.gz.part" "$DIR/files-$STAMP.tar.gz"

# 3. Keep the newest $KEEP of each.
for kind in db files; do
  ls -1t "$DIR"/$kind-*.* 2>/dev/null | tail -n +"$((KEEP + 1))" | while read -r old; do rm -f "$old"; done
done

log "ok db-$STAMP.dump ($(du -h "$DIR/db-$STAMP.dump" | cut -f1)), files-$STAMP.tar.gz ($(du -h "$DIR/files-$STAMP.tar.gz" | cut -f1))"
