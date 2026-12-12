# Deployment team (2)

**Mission:** every change reaches the right environment safely, and every release can be
trusted and rolled back.

| Seat | Member | Owns |
|---|---|---|
| DevOps and Platform Engineer | **Yash** (new) | CI/CD (`.github/`), Docker and `docker-compose.yml`, `infra/`, environments (local, preview, staging, production), Vercel and Hostinger DNS, secrets handling, backups, monitoring and alerts, cost watch. Brief: `.claude/agents/devops-engineer.md`. |
| Release, Security and Validation Engineer | **Lars** (from MES team) | Release gates and the definition of done for a release, e2e and smoke tests, migration safety (RLS checks pass), OT security for plant connections (IEC 62443 zones, read-only least privilege), on-prem edge install validation, audit trail checks, runbooks (`docs/runbooks/`), rollback drills. Took over CI gates from the retired QA seat. |

**Rules:** nothing goes to production without passing Lars's gate. No secret is ever committed
or pasted into chat; record where secrets are kept, never their values. Never touch
`~/Desktop/Ruveqa` or the old containers on :8000 without Swatantra's yes. Local Postgres is on
55432 and the object store is SeaweedFS.

**Hand-offs:** app code fixes → Developers. Architecture of environments → Vikram. Security
policy → Elena.
