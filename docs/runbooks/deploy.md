# Runbook: Deploy (go live)

**When to use:** putting new code live on www.ruveqalabs.com. Going live is done **together with
Swatantra** (D-016); never alone.

**How it runs today:** the website (Next.js) is on Vercel, project `ruveqalabs-com-v1`, built from
`frontend/`. The backend is this Mac: Docker (Postgres, Redis, S3) + the API on :8010, run from its
own worktree `~/ruveqalabs-backups/live`, reached through a Cloudflare quick tunnel whose address is
in Vercel's `API_URL`. `frontend/vercel.json` holds back automatic publishing of `main`.

## Steps

1. `make test` passes on the commit to release (lint, types, backend tests, frontend build).
2. Backup: `make backup` (or check `~/ruveqalabs-backups/nightly/backup.log` is from today).
3. Move the live worktree to the release commit:
   `cd ~/ruveqalabs-backups/live && git fetch && git checkout <commit>`.
4. Migrations, if any: `make migrate` from the live worktree.
5. Restart the API: stop the old uvicorn on :8010, then `make api` in the live worktree
   (log to `~/ruveqalabs-backups/api.log`).
6. Tunnel: if `curl -s $(cat ~/ruveqalabs-backups/tunnel-url)/api/health` fails, start a new one
   (`cloudflared tunnel --url http://127.0.0.1:8010`), write its URL to
   `~/ruveqalabs-backups/tunnel-url`, then run `~/ruveqalabs-backups/go-live-tunnel.sh` (waits for DNS,
   updates `API_URL`, redeploys).
7. Website: remove the hold in `frontend/vercel.json` in the same merge, merge to `main`
   (`git merge --no-ff`; `main` holds merge commits) and push. Vercel builds `main` in ~90 s.
   For a one-off without touching `main`: `vercel deploy --prod` from a clean worktree of the commit.

## Verify

- `https://www.ruveqalabs.com/api/health` returns 200.
- Sign in with a demo Employee ID; open the Quality hub and the app you just released.
- `vercel inspect www.ruveqalabs.com` shows the commit you meant.
- The watcher (`~/ruveqalabs-backups/watch.log`) shows no new DOWN line.

## Rollback

See `rollback.md`.
