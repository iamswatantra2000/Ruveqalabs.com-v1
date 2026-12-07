# Session 2026-12-07 · 8D/CAPA v1 development kickoff (council + dev squad)

Run in solo mode (the Chair played each seat). Present: Vikram, Ananya and Elena (council); Kabir, Rohan, Ira and Tanvi (dev squad). Rehan and Meher were not needed: there are no pricing or company questions in Slice 0 or 1.
Inputs: `docs/plans/8d-capa-v1.md` (D-001 pilot cut), spec tabs 10/12–15, Figma `xDBuhKqFlWOUsk0iHNofk7`, Tanvi's demo plant (`database/seeds/demo_brk220/`, spec v1.0).

## Where we are (Kabir)
- Done and committed: T0.1–T0.9. That covers the local stack, migrations, forced RLS with its suite, identity (sign-in, sessions, lockout), audit, the NCR stub API (`POST/GET /ncrs`), the app shell and the demo tenant seed (QE07).
- Still open in Slice 0:
  - **T0.10**: sign-in + NCR list UI (both pages are `return null`).
  - **T0.11**: CI (`ci.yml` is a placeholder).
  - **T0.12**: Mumbai environment.
  - **T0.13**: retro.
  - ADR-004/009/010/011 rewrites.

## Council guidance

**Vikram (architecture)**
- Build T0.10 on the API as it is today: `POST /auth/sign-in`, `GET /auth/me`, `GET/POST /ncrs`. Use the existing `/api/*` rewrite, so the cookie stays first-party.
- Don't add a client-state library. Read on the server (RSC + cookie forwarding) and use one small typed `api` helper.
- Slice 1 schema:
  - The 7 MES tables follow spec tab 10, plus Tanvi's mapping (`mapping/line3_export_v2.json`).
  - Every table carries `tenant_id`, `plant_id` and `import_job_id`, with forced RLS.
  - Load path: staging table → validation SQL → `COPY`/insert into the final table. Rollback deletes by `import_job_id`.
  - Monthly partitions wait until a pilot's volume needs them. The demo is about 640k rows; one table per type is enough.
- The mesdata column lists are Tanvi's proposals until the migration lands. Confirm them in the Slice 1 migration review, not before.

**Elena (trust)**
- CI must run the RLS suite against a real Postgres on every push. A green unit run alone doesn't count.
- No secrets in the workflow beyond throwaway CI database passwords.
- The sign-in page must not say whether an identifier exists (keep the backend's single error message), and it must show the lockout message.
- No pilot data goes anywhere near Neon. That stays true for the waitlist.

**Ananya (product)**
- "Done" for Slice 0 is unchanged: a QE signs in, creates an empty NCR, and a second tenant can't see it.
- The NCR list ships with only the columns the API has today: number, title, status, plant, created. Line, complaint and owner arrive with the full NCR form (Slice 2). No empty columns.
- The empty state copy must not promise data that isn't loaded. "Line 3 data … is loaded" comes back only once Slice 1 can say it truthfully.

## Dev squad plan (agreed)

| Task | Owner | Done when |
|---|---|---|
| T0.10 sign-in | Rohan | email or employee ID + password (+ workspace for employee IDs); wrong password, lockout and network errors shown; success lands on `/ncrs`; signed-out visitors to `(app)` are sent to `/sign-in` |
| T0.10 NCR list | Rohan | Figma 13:1151 and 13:1649 cut to today's API: header, "New NCR" (only if the user can raise one), table, empty state; inline "New NCR" form with title + plant creates an NCR and it appears at the top |
| T0.11 CI | Kabir | on push/PR: backend ruff + mypy + unit + integration + RLS against a Postgres 16 + Redis service; frontend typecheck + lint + no-raw-colours + build |
| Review | Ira | `make lint`, `make api-test`, `make web-check` green; sign-in → create NCR checked in the browser |
| Slice 1 prep | Tanvi | none; fixtures are ready (`out/line3_mes_week47.xlsx`, 14 broken fixtures, `expected_validation.json`) |

Waiting on Swatantra:
- **T0.12**, the Mumbai environment. It needs his AWS account and keys.
- The ADR-004/009/010/011 rewrites (owner: Swatantra, by 13 Dec per D-001). The squad can draft them on request.

No new decision for Swatantra came out of this session. It applies D-001 as decided.
