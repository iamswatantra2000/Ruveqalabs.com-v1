# Runbook: Rotate a secret

**When to use:** a secret may have leaked (pasted in chat, committed, on a screenshot, a laptop lost),
someone with access leaves, or once a year.

**Where secrets live today:** the live worktree's `.env` (`~/ruveqalabs-backups/live/.env`) and the
main folder's `.env`; Vercel env vars (`API_URL` is not secret). Never in git, never in a note.

| Secret | Effect of rotating |
|---|---|
| `LLM_API_KEY` | none for users; make a new key in the Anthropic console, delete the old one |
| `SMTP_URL` password | emails fail until updated |
| `POSTGRES_*_PASSWORD` | the API can't connect until `.env` and the role agree |
| `LOGIN_ID_PEPPER` | **every Employee ID stops working**: all must be reissued |
| `S3_SECRET_ACCESS_KEY` | uploads and downloads fail until the S3 key file and `.env` agree (`docker compose up -d s3` re-reads it) |

## Steps

1. Make the new value (provider console, or `openssl rand -base64 32`).
2. Database role passwords: `docker exec <pg> psql -U postgres -c "ALTER ROLE ruveqa_app PASSWORD '<new>'"`
   (same for `ruveqa_owner`), then update both `.env` files.
3. Other secrets: update both `.env` files.
4. Restart the API on :8010.
5. Revoke the old value at the provider (Anthropic key, SMTP app password).
6. `LOGIN_ID_PEPPER` only: reissue every Employee ID with
   `uv run python -m scripts.issue_employee_ids --workspace <slug> --out ids.csv --replace-all`
   per tenant, hand the CSVs over, then delete them.
7. If it leaked through git: rotating is the fix; rewriting history is not enough (the repo is public).

## Verify

- `curl -s http://127.0.0.1:8010/api/health` returns 200 and sign-in works.
- For the LLM key: one AI draft works. For SMTP: one reminder (`make reminders w=demo`) is sent.

## Rollback

Put the old value back only if it has not leaked and the new one fails; otherwise fix forward.
