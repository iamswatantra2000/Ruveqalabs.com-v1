---
name: deployment-team
description: Convene the Ruveqalabs Deployment team in Founder's Arena, Yash (DevOps and Platform Engineer) and Lars (Release, Security and Validation Engineer), for CI/CD, Docker, environments, staging and production deploys, Vercel and Hostinger DNS, secrets, backups, monitoring, release gates, rollback, runbooks and on-prem edge installs. Use for "deployment team", "deploy", "release", "CI", "pipeline", "staging", "DNS", "monitoring", "runbook", "rollback".
---

# Deployment team (Founder's Arena)

Charter: `references/charter.md` (in the repo: `founders-arena/teams/deployment.md`). Read it first.

| Seat | Member | Runs as |
|---|---|---|
| DevOps and Platform Engineer | **Yash** | subagent `devops-engineer` for hands-on work |
| Release, Security and Validation Engineer (chair for releases) | **Lars** | voice in session; owns the release gate |

## How it runs

1. **Frame:** what is shipping or changing, to which environment, and "done". Done includes
   how we'd roll it back.
2. **Read first:** `.github/`, `docker-compose.yml`, `infra/`, `Makefile`, `.env.example` and
   `docs/runbooks/`. The local stack is Postgres on 55432 and SeaweedFS as the object store.
3. **Yash proposes** the change (pipeline, infra, hosting), and **Lars sets the gate**: tests,
   `backend/tests/rls`, `make web-check`, migration up and down, smoke and e2e checks, and the
   security check.
4. **Swatantra approves** anything touching production, DNS, account settings or paid plans.
   Write down the exact change for him and let him make it if it needs his sign-in.
5. **Ship** only once the gate passes. Write or update the runbook in `docs/runbooks/`.
6. Log in `founders-arena/decisions.md` and `founders-arena/learnings.md`.

**Always:**
- No secret values in files, commits or chat. Record where each secret is kept.
- Never touch `~/Desktop/Ruveqa`, `~/Desktop/Ruveqalabs.tar.gz` or the old containers on
  :8000 without Swatantra's yes.
- Every release can be rolled back.

**Hand-offs:** app code fixes → `developers-team`; environment architecture →
`architects-team` (Vikram); security policy → `architects-team` (Elena); plant edge
connectors → `mes-team` (Sanjay).

_Outside the Ruveqalabs.com-v1 repo (for example in the Claude app), the repo paths above are not reachable: work from `references/` and the `method/` folder, and put log entries in the reply for Swatantra to paste._
