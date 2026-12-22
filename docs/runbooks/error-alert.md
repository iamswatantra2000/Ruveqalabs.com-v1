# Runbook: An error alert came in

**Two kinds of alert:**
1. **macOS notification "Ruveqalabs: something is down"** from the watcher
   (`~/ruveqalabs-backups/bin/watch.sh`, every 5 minutes, installed by `make watch-install`). It fires
   once when a check breaks and once ("back up") when all pass again. Log: `~/ruveqalabs-backups/watch.log`.
2. **Email "[Ruveqalabs …] API error: <Type> on <route>"** from the API (`app/core/alerts.py`), when
   `ALERT_EMAIL` and `SMTP_URL` are both set. One email per kind of error per 15 minutes. It holds
   no personal data; the request ID finds the full error in the log.

## Steps: watcher notification

Read the last line of `watch.log`, then:

| Problem | Fix |
|---|---|
| `postgres container is …` / `s3 container is …` | Docker Desktop running? `make up` |
| `API on this Mac is not answering` | start it from `~/ruveqalabs-backups/live`: `make api` |
| `public tunnel address is not reaching the API` | API up but tunnel dropped (Mac slept): new tunnel → `go-live-tunnel.sh` (see `deploy.md` step 6) |
| `last backup is N hours old` / `no nightly backup found` | `make backup`; check `nightly/backup.log` and `launchctl print gui/$(id -u)/com.ruveqalabs.backup` |

## Steps: error email

1. Find the error: `grep <request id> ~/ruveqalabs-backups/api.log`.
2. One user, one action → fix in the next release. Many users or a whole app down → fix now or
   `rollback.md`.
3. If the error is in AI calls, see `llm-outage.md`.

## Verify

The watcher logs `OK all checks pass again` and the notification "Ruveqalabs: back up" shows.

## Rollback

Not applicable. To silence the watcher for a planned stop: `launchctl bootout gui/$(id -u)/com.ruveqalabs.watch`;
bring it back with `make watch-install`.
