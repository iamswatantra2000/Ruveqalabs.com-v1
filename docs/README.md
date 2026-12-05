# docs

## Layout
- `adr/` — Architecture Decision Records, one short file per decision (context, options, decision, reason, consequences).
- `runbooks/` — step-by-step operations: deploy, rollback, restore, onboard/offboard tenant, rotate secret, LLM outage.
- `api/` — API notes; the OpenAPI spec is generated from the backend, not hand-written.
- `retros/` — one file per slice: Learnings and Decisions (with why), kept separate.

## Rules
- A changed decision gets a new ADR that supersedes the old one; ADRs are never rewritten.
- Runbooks are written so someone else could follow them at 2 a.m.
