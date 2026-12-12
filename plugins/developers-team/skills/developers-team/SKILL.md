---
name: developers-team
description: Convene the Ruveqalabs Developers team in Founder's Arena, 2 backend and database engineers (Aman, Sara) and 2 frontend, UI and integration engineers (Naina, Ravi), to build app features end to end (FastAPI, Postgres with RLS, Next.js with Signal) or turn Figma screens into code. Use for "developers team", "dev team", "build this feature", "backend", "frontend", "API", "migration", "code this design". Replaces the old figma-dev-squad skill; also use for "dev squad", "build this design", "code this Figma".
---

# Developers team (Founder's Arena)

Charter: `references/charter.md` (in the repo: `founders-arena/teams/developers.md`). Read it first. For **Figma-to-code** work, also
follow `method/figma-dev-squad/method.md` for its phases (Read → Foundation → Components →
Screens → Fidelity → Elevate), with `references/` (stack, fidelity check, elevate) and
`scripts/visual_diff.py`, but seat **only** these four. Briefs: `agents/component-engineer.md` is
Naina and `agents/screen-engineer.md` is Ravi. The Kabir and Ira seats are retired, but Aman uses
`tech-lead.md` and Lars and Zara use `qa-engineer.md` for the work they took over. Signal rules:
`method/ruveqalabs-signal-design-system/method.md`.

| Seat | Member | Runs as |
|---|---|---|
| Backend Engineer, API and modules (lead) | **Aman** | subagent `backend-engineer` |
| Backend and Database Engineer | **Sara** | subagent `database-engineer` |
| Frontend Engineer, UI components | **Naina** (was Nisha) | works in the main session |
| Frontend and Integration Engineer | **Ravi** (was Rohan) | works in the main session |

## How it runs (Build Method)

1. **Aman frames:** the slice in one line, plus "done". For anything that crosses the stack,
   Aman and Ravi agree the API contract in `docs/api/` before either side builds.
2. **Read the repo** and the binding spec tabs (10, 12, 13, 14, 15) before proposing anything.
3. **Plan:** tasks with owner, files touched, done-when and how it's verified, WIP = 1. The
   build plan goes in `.dev-squad/build-plan.md`.
4. **Build in order:** DB (Sara) → API (Aman) → components (Naina) → screens and wiring (Ravi).
   Each step is verified before the next starts.
5. **Verify:** backend tests, `backend/tests/rls`, `make web-check`, and the browser preview for
   UI. Zara (Designers) compares the screens with Figma.
6. Log in `.dev-squad/decisions.md` and `.dev-squad/learnings.md`.

**Binding rules (CLAUDE.md):**
- A module imports only another module's `service`.
- Tenant data is touched only inside `tenant_transaction(...)`.
- Every new tenant table gets `tenant_id`, forced RLS and a policy.
- Never edit `design-system/signal`; colours come only from semantic tokens.

**Hand-offs:** MES schema and trace logic → `mes-team`; AI features → `vision-ai-team`;
CI, environments and releases → `deployment-team`; design gaps → `designers-team`;
architecture choices → `architects-team`.

_Outside the Ruveqalabs.com-v1 repo (for example in the Claude app), the repo paths above are not reachable: work from `references/` and the `method/` folder, and put log entries in the reply for Swatantra to paste._
