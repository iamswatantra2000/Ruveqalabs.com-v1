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

## Slice 3 · Find cause (code only) — planned 14 Dec (D-003)

Aman frames: **for a confirmed NCR, rank the factors that separate the bad parts from the good ones,
with every number reproducible and every row traceable to its source.** No AI in this slice; it is the
evidence the AI D4 draft (Slice 4a) will cite.

### Done when (from `evals/cases/001-brk220-crack-die-t42.json`)
1. On NCR-MNS-2026-014 the Find cause step shows, in order: `press_force@ST20` (529 above 195 kN USL in
   the range, 0 before the change), `tool_id=T-42@ST20`, `inspector=OP29@ST30`.
2. Coil ML-8815, shift C, nut lot CL-31xx, the ST30 P-3 change and the ST10 slug alarm are **not** in
   the top 3; ML-8815 is shown as "ruled out" with the reason (same coil before the T-42 change ran clean).
3. Every factor opens an evidence drawer with the source rows (table, row, import) it was computed from.
4. Findings are stored once per NCR (frozen like `containment`), so a later re-import doesn't change
   what the 8D cites. Re-run is explicit and audited.
5. Known-answer test green in `backend/tests`; RLS suite green; `make web-check` green; browser check.

### Method (Aman + Sara; numbers from code)
- **Groups:** bad = returned serials + in-house rejects with the NCR's defect code; good = other parts
  on the same line in the comparison window (the range plus the same length before it).
- **Numeric parameters** (process_parameters): share above/below limit bad vs good, mean shift, and
  a step-change test at known events. **Categorical** (tool per station, material lot, inspector,
  shift): defect rate with vs without, as lift with a minimum-count floor.
- **Confound check:** for each candidate, re-test inside the strata of a stronger factor (e.g. coil
  ML-8815 split by before/after the T-42 change). If the effect vanishes, it is "ruled out", with the
  reason stored. This is what keeps ML-8815 out.
- **Escape factors** (why it wasn't caught) ranked separately from occurrence factors: inspector pass
  rate on parts later found bad, at the detecting station.
- Score = effect size × coverage of bad parts; ties broken by time proximity to the range start.

### Gap found: two sources the eval cites are not in the database
The case cites `change_log CHG-L3-2026-0412` and `operator_certification OP29 … valid_to 31-10-2026`.
Today only the 5 MES tables load; the change register and training matrix files are in the seed but
not imported. **Decision for Swatantra** (see the reply): add both now (two small tenant tables +
import of the two seed files), or rank OP29 from quality_results alone and add them in Slice 4a.

### API contract (Aman + Ravi; to `docs/api/find-cause.md` before build)
- `POST /ncrs/{id}/findings` → runs the ranking, stores it, returns `Findings` (QE, IMPORT/INVESTIGATE right).
- `GET /ncrs/{id}/findings` → stored findings: `occurrence[]`, `escape[]`, `ruled_out[]`, `timeline[]`,
  each factor `{key, label, kind, score, stats{…}, evidence[{table, source_row, import_job_id, summary}]}`.
- `POST /ncrs/{id}/findings/{key}/decision` → confirm / dismiss with a comment (audited). Doesn't move NCR state.

### Tasks (WIP = 1)
| # | Owner | Task | Done when |
|---|---|---|---|
| 3.1 | Sara | migration: `ncr_findings` (tenant_id, forced RLS, policy), + change_log / operator_certs if chosen | RLS suite green |
| 3.2 | Aman | `investigation.service.rank_factors()` via `mesdata.service` only; known-answer test on BRK-220 | test reproduces the eval's top 3 + not-a-cause |
| 3.3 | Aman | findings API + audit; contract in `docs/api/find-cause.md` | API tests green |
| 3.4 | Naina | factor card, evidence drawer, ruled-out row, from the preview parts | Signal tokens only, web-check green |
| 3.5 | Ravi | NCR workspace step 2 wired to the API (replaces `/preview/8d/find-cause` sample data) | browser: BRK-220 shows the right top 3 |

### After Slice 3 (outline)
- **4a AI D4:** `ai_gateway` pipeline (Anthropic API, model from config), masking of operator IDs and
  customer names, JSON-schema output, citation check against `ncr_findings` evidence, `llm_calls`
  table (tokens, cost, model), per-tenant cost cap + AI-off switch, fake provider for tests, eval runner.
- **4b AI D2:** problem statement words over code-filled 5W2H numbers, same pipeline.
- **5:** approve / return (no self-approval), CAPA tasks, close, Word + PDF export. D5–D8 by people.
- **6:** Ask the MES, if time allows.

## Next: 8D for any plant (approved 17 Dec)

Plan, scope and step 1 tasks: `docs/plans/8d-any-plant.md`.

## 8D for any plant, step 3: an 8D with no plant data (started 17 Dec)

Design: ADR-014 and `design-squad/8d-no-plant-data/`. Contract: `docs/api/8d-by-hand.md`.

### Done when
1. A plant with no data takes a complaint to a closed 8D, with lots or with serials. No step ends in "add plant data".
2. Typed facts are marked "Entered by hand" in the app, the PDF, the Word file and the history. They are never ranked.
3. Every returned lot is in the blocked list, or blocking is refused. Pieces are added up, not rows.
4. Numbers that are in the plant data can't be entered by hand; they are traced.
5. `plant_changes` passes the isolation suite. BRK-220 still gives 1,246 parts and the same top 3 causes.
6. The nine approved screens work in light and dark.

### Tasks, in order
| Task | Owner | Verified by |
|---|---|---|
| Migration 0012, `ncr_items` columns, `plant_changes` | Sara | `tests/rls`, `test_migrations`, `alembic check` |
| Raise, contain and find cause by hand; report marks | Aman | `test_by_hand.py`, full suite |
| By-hand marker and forms | Naina | `npm run check` |
| Screens and wiring | Ravi | browser walk, light and dark, against Figma |

## 8D for any plant, step 4: plant settings (started 17 Dec)

Design: ADR-015. Two slices, WIP = 1.

### 4a · Time zone (built 17 Dec)
Done when:
1. The same export gives the same parts and wording at plants in India, Berlin and Chicago, each in its own time.
2. Nights when the clocks change warn and load. A range set by hand never leaves out a part made in the repeated hour.
3. No code assumes India time. The PDF and Word file name the zone.
4. BRK-220 still gives 1,246 parts.

| Task | Owner | Verified by |
|---|---|---|
| Migration 0013, `plants.time_zone`, no default | Sara | up, down, `alembic check`, existing plants keep India time |
| Zone through import, trace, causes, 8D, PDF, Word | Aman | `test_times.py`, `test_plant_time.py`, full suite |
| `lib/plant-time.ts`; every function needs a zone | Naina, Ravi | type check, a year of round trips in 6 zones, browser walk as a Chicago plant |

### 4b · The other five settings and the screen (ADR-015 approved 17 Dec)
Screens approved and built 17 Dec.

Done when:
1. A brand-new plant with only a time zone loads its own export, names its defects and locations once, and contains an NCR in its own words.
2. Limits judge only the part, station, measurement and unit they name. With none set, the screen says so instead of 0.
3. No staff ID of any plant reaches the AI provider.
4. Only a plant admin can change settings, and every change is in the audit log.
5. BRK-220 still gives 1,246 parts and the same causes.

| Task | Owner | Verified by |
|---|---|---|
| Migration 0014, three tables, two plant columns | Sara | up, down, up with data, `alembic check`, `tests/rls` |
| `masterdata` API; limits and code names joined when reading | Aman | `test_plant_settings.py` (unit and integration), full suite |
| Seven screens, defect list and place names across the 8D | Naina, Ravi | `make web-check`, browser walk as admin and engineer, light and dark |

## 8D for any plant, step 5: match your columns (screens approved 17 Dec)

Design: `design-squad/match-columns/`. Contract: `docs/api/import-columns.md`.

### Done when
1. An Excel or CSV file the app has never seen loads after its columns are matched, with any measurements.
2. The next file of that shape needs no matching. If it has a new column, only that one is asked.
3. One real row is read back before a layout's first load, and shows what will be stored.
4. Nothing is guessed: an unclear column, date, number or result word is asked about or refused.
5. A file that tracks lots is refused in plain words (lots are step 6).
6. `import_layouts` passes the isolation suite. BRK-220 still gives 1,246 parts and the same causes.

### Tasks, in order
| Task | Owner | Verified by |
|---|---|---|
| Migration 0015, `import_layouts`, `import_jobs.match` | Sara | up, down, `alembic check`, `tests/rls` |
| CSV, column guesses, layouts, checking any file | Aman | `test_import_columns.py` (unit and integration), full suite |
| Matching screens on the import page and in Raise an NCR | Naina, Ravi | `make web-check`, browser walk, light and dark |

## 8D for any plant, step 6: better tracing (ADR-014)

### Done when
1. A plant that only tracks lots gets the right suspect quantity. The ADR's example gives 10,000 pieces, 7,000 in the warehouse and 3,000 at the customer.
2. Two machines at one station are kept apart. A tool change that names no machine proves nothing where there are several.
3. When no run holds every returned part, the ones that hold most are shown with the parts they miss. Nothing is chosen for the engineer, and a choice needs a reason.
4. The fake lot-only plant goes from a complaint to a closed 8D and matches its answer key.
5. BRK-220 still gives 1,246 parts and the same causes.

### Tasks, in order
| Task | Owner | Verified by |
|---|---|---|
| Migration 0016: lot, pieces, start time, machine, pieces checked and failed | Sara | up, down, `tests/rls` |
| Lot files and tool-change lists in the column matching | Aman | `test_import_columns.py`, `test_lots_and_machines.py` |
| Runs per machine, pieces from the newest export, partial matches, causes on lots | Priya, Aman | `test_lots_and_machines.py`, full suite |
| Fake lot-only plant with an answer key | Tanvi | `database/seeds/demo_hsg40`, `test_lot_plant.py` |
| Lots and pieces on every screen, "3 of 4 share this" | Naina, Ravi | `make web-check`, browser walk, light and dark |

## 8D for any plant, step 7: customer-ready 8D

### Done when
1. An engineer adds photos to the problem, containment, root cause and the finished fix. They show in the app, the PDF and the Word files, with their captions.
2. The 5-Why is a list anyone can write, change or extend, with AI on or off. Each file prints it from that list.
3. One customer-style Word form comes out filled: no field left empty that the app knows, nothing retyped.
4. A photo is only seen by people who can see its NCR, and carries no location or camera data.
5. The approved 8D can't change: after approval only photos of the fix can be added.

### Tasks, in order
| Task | Owner | Verified by |
|---|---|---|
| Migration 0017, `ncr_photos` | Sara | up, down, `tests/rls` |
| Photo upload, 5-Why rows, form filler | Aman | `test_customer_ready.py`, unit tests |
| Photos, 5-Why editor, form download | Naina, Ravi | `make web-check`, browser walk, light and dark |

## 8D for any plant, step 8: deadlines and reminders

### Done when
1. An NCR holds the date the customer wants the 8D by. It can be changed until the NCR closes, and every change is in the history.
2. One list shows every late 8D and action in the person's plants, most days late first. Late starts the day after the due date, on the plant's own calendar.
3. The owner of a late action gets an email the first day it is late, then every 7 days until it is done. Running the job twice sends nothing twice.
4. With no mail server set, nothing is sent and nothing is marked as sent.
5. An email names the action and the NCR number only: no customer, no part, no cause.

### Tasks, in order
| Task | Owner | Verified by |
|---|---|---|
| Migration 0018: due date, owner's email, `reminders` | Sara | up, down, `tests/rls` |
| Late list, due date, mail adapter, reminder job | Aman | `test_deadlines.py`, unit tests |
| Due date, late list, email on screen | Naina, Ravi | `make web-check`, browser walk, light and dark |
