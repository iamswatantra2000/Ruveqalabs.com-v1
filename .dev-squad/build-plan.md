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

## Slice 1 · Data import (started 7 Dec)

### Done when
1. A QE uploads `line3_mes_week47.xlsx` on `/imports`. They see 5 sheets detected (9,840 / 39,360 / 19,680 / 6 / 9,912) under template "Line 3 export v2". The report shows **78,612 ready · 164 warnings · 22 errors**, row by row, and it equals `expected_validation.json` (level, sheet, row, column, code). Load is refused.
2. They upload `line3_mes_week47_fixed.xlsx` and load it in one transaction. The database then holds:
   - production_events: 49,200 + the dispatched rows
   - process_parameters: 39,360, with ST20 limits 160–195 kN
   - material_consumption: 19,680
   - equipment_events: 6
   - quality_results: 9,912, of which 164 are `CRK-01` with raw_value `cracked`

   Every row carries the job's `import_job_id`, and timestamps are stored in UTC.
3. Uploading the same file again is blocked: "already imported as IMP-…".
4. Rollback removes every row of that job and leaves other jobs untouched.
5. A second tenant sees none of these rows. The RLS suite discovers the new tables by itself.
6. The broken fixtures b02–b06, b10, b11 and b13 give the issues `expected_validation.json → variants` lists. Deferred: b07 and b12 (CSV), b09 (master lots), with reasons in decisions.md.
7. A data-health card shows the period covered, parts, stations and the last import.

### Design (thinnest version that meets the done list)
- **ingestion** owns `import_jobs` (IMP-0001 per tenant, sha256, status, sheets, summary, issues JSON capped at 2,000).
  - Pure functions: `reader.py` (bytes → visible sheets, header row found, aliases), `template.py` (built-in "Line 3 export v2" with master limits and defect codes) and `validate.py` (rows → issues + normalised records). They are unit-tested on Tanvi's fixtures.
- **mesdata** owns the 5 MES tables needed now: production_events, process_parameters, material_consumption, quality_results, equipment_events. change_log and operator_certification follow in Slice 3 with their files.
  - Its service exposes `copy_rows(session, table, rows)` (COPY inside the tenant transaction), `delete_job(session, job_id)` and `health(session, plant_ids)`.
- **Flow:** upload (API puts the file in S3, then detect + validate, about 1 s for the week file) → report → load (re-read from S3, re-validate, COPY) → rollback (delete by job).
- **Storage:** `core/storage.py` with S3 (SeaweedFS locally) and an in-memory store for tests and CI.

## Slice 2 · Trace + contain (started 7 Dec)

### Done when
1. **New NCR** (`/ncrs/new`, Figma 6:290): customer, complaint ref, part, defect code, affected serials, description.
   - Pasted serials are checked against the plant's MES data as you type.
   - An unknown serial is listed inline (13:1364) and "Create and investigate" stays disabled.
   - With the 14 CC-2026-118 serials it says "All 14 serials found · L3 · 20–21 Nov".
2. Create and investigate → NCR status **Investigating**, workspace step 1 Contain (4:2) suggests the suspect range:
   - **die T-42 at ST20, 1,246 parts, BRK220-L3-0047812 → 0049057**, starting 20 Nov 21:55;
   - **529** parts outside a process limit, **14** returned, **161** caught in-house;
   - where now: CUST 525 · WH-2 448 · FG-07 112 · SCRAP 161.
   - "Adjust range" lists the other runs that contain every returned part (nut lot CL-3109 1,371 · ST30 punch P-3 2,045 · ST10 3,823 · ST40 4,285 · coil ML-8815 4,874), shortest first.
3. Confirm range and block (BLOCK_STOCK only) → status **Contained**; the range and counts are frozen on the NCR.
   - Containment tasks: sort WH-2 (448), sort FG-07 (112), tell the customer (525 at OEM-A); SCRAP needs no task.
   - Audit rows for created, investigation started, range confirmed, every task tick.
4. Floor mode (`/floor`, 6:358): a supervisor (or a BLOCK_STOCK holder) ticks a task; the QE workspace shows it within 5 s (polling).
5. Status moves only through the state machine: draft → investigating → contained; anything else is a 409. Auditors / viewers can't confirm (403); the second tenant sees nothing; the RLS suite finds the two new tables.
6. Known-answer integration test: load `week47_fixed`, raise the NCR with the 14 serials, assert the numbers in 2 and the tasks in 3.

### Design
- **Rule for the suggested range:** the shortest unbroken run containing every returned part, where a run is either all parts between two tool changes at one station, or a run of one material lot. Ties go to the tool run. It's explainable in one sentence and needs no AI. Open-ended runs end at the last part loaded, and the screen says so.
- **mesdata.service** gets the read queries: `serial_check`, `runs_containing`, `range_profile`. **investigation.service** composes them into a `Trace` (no tables yet). **ncr** owns the state machine, `ncr_items` (returned serials) and `containment_tasks`; it calls investigation.service only.
- The trace is computed on read until confirmed, then frozen as JSON on the NCR (`containment`), so re-imports can't change what was blocked.
- Floor PIN sign-in on enrolled tablets waits (devices.py is a stub). For now, floor mode is a normal signed-in route without the rail, with 48 px targets. Demo supervisor SV04.

## UI v2 · light-first rework (started 12 Dec)

Source: Figma xDBuhKqFlWOUsk0iHNofk7, page "8D Copilot · v2 rework" (21:1167); notes in `design-squad/ruveqalabs-8d-copilot/` (round 4).

### Done when
1. The app opens in **Light** with the token gradient wash (accent/subtle top left, ai/border top right). The top bar switch flips to Dark and the cookie remembers it.
2. **Top bar v2** (64 px, glass surface): logo | plant picker | ⌘K search | sun/moon switch | bell | profile. **Left rail v2**: Home · NCRs (count) · Imports · Ask the MES · Audit · Docs, plus the MES-data footer card.
3. **Button v2 "Ink"** (radius 7, 36/30 px): Primary (ink fill), Secondary, Ghost and AI (ink with a gradient stroke, glow and sparkle). Every existing screen uses it through `features/ncr/ui.ts`.
4. **Home** (24:1557): greeting, stage strip with real counts, an "Up next" hero and a "Then" queue from the real NCR list.
5. **NCR list** (22:1188): tabs, grouped rows with an urgency edge and a stage track, a peek panel (23:1346) and a caught-up state (23:1702).
6. **Find cause** (25:1637) and **Write 8D** (26:1741): investigation and 8D have no backend yet, so these are design previews at `/preview/8d/*`, flagged "sample data".
7. `npm run check` passes (raw-colour lint included), in both themes.

### Data rule
Real screens show only real API fields. Stage comes from status: draft/investigating → Contain, contained → Find cause, in_review → Approve, approved → Act and close, closed → Closed. We don't fabricate a due date or an owner; those columns join with their slices.
