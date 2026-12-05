# tests

Cross-stack tests only. Unit and integration tests live next to their code (`backend/…/tests`, `frontend/…`).

## Layout
- `e2e/` — Playwright capstone: sign in → import → NCR → containment → investigation → cited 8D → approval → CAPA → PDF,
  on the BRK-220 demo data, in under 15 minutes.

## Rules
- Runs against the full local stack (`make up` + `make seed`) and against staging after deploy.
- Uses fake tenants only; one test also checks that a second tenant sees nothing.
