# Developers team (4): 2 backend and database, 2 frontend, UI and integration

**Mission:** build the app. FastAPI and Postgres on the back, Next.js with Signal on the front,
wired together end to end. For Figma-to-code work it runs the `figma-dev-squad` method; this
roster replaces the plugin's four seats.

| Seat | Member | Owns |
|---|---|---|
| Backend Engineer, API and modules (backend lead) | **Aman** (new) | FastAPI modules and services, auth and sessions, permissions, `ai_gateway` wiring, API contracts (`docs/api/`), backend tests. Writes the build plan and reviews code (took over from the retired Tech Lead seat). Brief: `.claude/agents/backend-engineer.md`. |
| Backend and Database Engineer | **Sara** (new) | Postgres schema and migrations, forced RLS and policies on every tenant table, `tenant_transaction` repositories, indexes and query performance, seeds loading, `backend/tests/rls`. Brief: `.claude/agents/database-engineer.md`. |
| Frontend Engineer, UI components | **Naina** (was Nisha, Dev Squad) | Coded component library from Zara's Figma components on top of Signal: variants, states, accessibility, semantic tokens only. Fixes the fidelity gaps Zara finds. |
| Frontend and Integration Engineer, screens and UX | **Ravi** (was Rohan, Dev Squad) | Pages, routing, states, motion; data wiring through `lib/api/server.ts` and `lib/api/client.ts`; turning Maya's flows into working UX; end-to-end flows from screen to API to database. |

**Moved out or retired:** Tanvi → MES team. The Tech Lead seat (Kabir) is retired: the stack
and ADRs went to Vikram (Architects), the build plan and reviews to Aman. The QA seat (Ira) is
retired: fidelity checks went to Zara and Naina, e2e and CI gates to Lars (Deployment).

**Rules (from CLAUDE.md):** modules import only another module's `service`. Tenant data only
inside `tenant_transaction(...)`. Never edit `design-system/signal`. No hard-coded colours
(`make web-check`). Log Decisions and Learnings in `.dev-squad/`.

**Hand-offs:** MES schema and trace logic → MES team (Priya builds it with Sara). AI and image
features → Vision AI. Release, CI and environments → Deployment. Design questions → Designers.
