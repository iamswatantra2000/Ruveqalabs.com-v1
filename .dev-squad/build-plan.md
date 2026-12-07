# Build plan: 8D/CAPA Copilot v1 (dev squad)

The source of truth for scope is `docs/plans/8d-capa-v1.md`. This file covers how the squad builds it.
Kickoff record: `council/sessions/2026-12-07-dev-kickoff.md`.

## Stack (existing, unchanged)
- **Frontend:** Next.js 16 App Router + TS + Tailwind v4 + Signal tokens (`design-system/signal`, never edited). Icons are lucide.
- **Backend:** FastAPI modular monolith, Postgres 16 with forced RLS, Redis sessions.
- **One origin:** the browser calls `/api/*`, which `next.config.ts` rewrites to FastAPI. The session cookie is `rq_session`.

## Data access rule (frontend)
- **Server components** read through `lib/api/server.ts`. It forwards the cookie, sends a 401 to `/sign-in`, and is typed against the backend schemas.
- **Client components** only write (sign-in, create NCR) through `lib/api/client.ts`, then call `router.refresh()`.

## Screen list, Slice 0

| Spec id | Route | Figma | States |
|---|---|---|---|
| S01b+c Sign-in | `/sign-in` | (round 1 flows only; built from Signal patterns) | default, invalid, wrong credentials, locked, network error, sending |
| S08 NCR list | `/ncrs` | 13:1151, empty 13:1649 | list, empty, create open, creating, create error |

The list columns follow today's API: NCR, Title, Plant, Status, Created. Line, complaint and owner join in Slice 2.

## Build order
T0.10 sign-in → T0.10 NCR list + create → T0.11 CI → verify. T0.12 (AWS) and the ADRs wait on Swatantra. Then Slice 1 import.
