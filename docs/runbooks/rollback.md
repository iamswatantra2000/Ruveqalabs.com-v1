# Runbook: Roll back a release

**When to use:** right after a deploy, the site or an app is broken and a fix is not minutes away.

## Steps

1. **Website:** in Vercel, promote the previous production deployment:
   `vercel ls ruveqalabs-com-v1 --prod` → `vercel promote <previous-url>` (needs Swatantra's 2FA
   if Vercel asks). This is instant and does not touch `main`.
2. **API:** in `~/ruveqalabs-backups/live`, `git checkout <previous commit>` and restart the API on :8010.
3. **Database**, only if the release ran a migration that broke data:
   - If the migration has a working downgrade: `make migrate-down` once per migration, from the live worktree.
   - Otherwise restore the dump taken just before the release (`restore.md`). Anything written since
     that dump is lost; say so to whoever used the app in between.
4. **`main`:** `git revert -m 1 <merge commit>` and push, so the next automatic build doesn't bring
   the broken code back.

## Verify

Same checks as `deploy.md` → Verify, against the old commit.

## Rollback

Of the rollback: redeploy the release commit with `deploy.md` once it is fixed.
