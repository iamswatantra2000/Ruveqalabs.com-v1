#!/bin/sh
# Every 5 minutes (launchd: infra/launchd/com.ruveqalabs.watch.plist): is the live app up on this Mac?
# Checks the database and file containers, the API on :8010, the public tunnel address, and that the
# last nightly backup is under 26 hours old. Shows a macOS notification only when a check changes
# (broken, or fixed again), so a long outage is one notification, not one every 5 minutes.
# Log: ~/ruveqalabs-backups/watch.log. Runbook: docs/runbooks/error-alert.md.
# Self-contained like backup.sh: `make watch-install` copies it to ~/ruveqalabs-backups/bin/.
set -u
PATH="/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:$PATH"
B="${BACKUP_HOME:-$HOME/ruveqalabs-backups}"
API="${API_HEALTH:-http://127.0.0.1:8010/api/health}"
STATE="$B/.watch-state"
mkdir -p "$B"; touch "$STATE"

problems=""
add() { problems="$problems$1
"; }

for s in postgres s3; do
  id=$(docker ps -q -f label=com.docker.compose.project=ruveqalabs -f label=com.docker.compose.service=$s 2>/dev/null)
  st=$( [ -n "$id" ] && docker inspect -f '{{.State.Health.Status}}' "$id" 2>/dev/null || echo "not running")
  [ "$st" = healthy ] || add "$s container is $st"
done

curl -fsS -m 10 "$API" > /dev/null 2>&1 || add "API on this Mac is not answering"

if [ -s "$B/tunnel-url" ]; then
  curl -fsS -m 15 "$(cat "$B/tunnel-url")/api/health" > /dev/null 2>&1 || add "public tunnel address is not reaching the API"
fi

last=$(ls -1t "$B"/nightly/db-*.dump 2>/dev/null | head -1)
if [ -z "$last" ]; then add "no nightly backup found"
else
  age=$(( ($(date +%s) - $(stat -f %m "$last")) / 3600 ))
  [ "$age" -lt 26 ] || add "last backup is $age hours old"
fi

now=$(date '+%Y-%m-%d %H:%M:%S')
was=$(cat "$STATE")
problems=$(printf '%s' "$problems")   # drop the trailing newline so it compares equal to the saved state
if [ "$problems" != "$was" ]; then
  if [ -n "$problems" ]; then
    first=$(printf '%s' "$problems" | head -1); n=$(printf '%s' "$problems" | grep -c .)
    echo "$now DOWN $(printf '%s' "$problems" | tr '\n' ';')" >> "$B/watch.log"
    osascript -e "display notification \"$first ($n problem(s)). See docs/runbooks/error-alert.md\" with title \"Ruveqalabs: something is down\" sound name \"Basso\"" 2>/dev/null
  else
    echo "$now OK all checks pass again" >> "$B/watch.log"
    osascript -e 'display notification "All checks pass again." with title "Ruveqalabs: back up"' 2>/dev/null
  fi
  printf '%s' "$problems" > "$STATE"
fi
[ -z "$problems" ]
