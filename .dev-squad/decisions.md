- [Tanvi] Decision: One canonical BRK-220 dataset anchored on the numbers repeated most (20 Nov 21:55 die change, 1,246 suspect, 529 > 195 kN, 14 returned, week-47 file counts 9,840/39,360/19,680/6/9,912 → 78,612/164/22); the screens or copy that disagree get changed instead | Options: match every screen as drawn; pick one anchor set | Why: the screens contradict each other (Ask's ML-8815 range ends before the die change; drawer uses BR8001 while import uses BRK220-L3-0047812), so no dataset can satisfy all of them.
- [Tanvi] Decision: OP29 is the C-shift ST20 operator who also does the ST30 crack check with an expired VIS-CRK cert (escape cause), not a cause of the cracks themselves | Options: OP29 as setter who mis-set the die; OP29 as inspector only | Why: it fits the Map sample (Opr OP29 on ST20), the Find cause screen and landing ("inspector OP29"), and the blueprint's "was the inspector certified?", and gives the 8D a clean occurrence + escape pair.
- [Tanvi] Decision: Root cause = T-42 regrind (radius R1.6 vs R2.0), shown by T-42 running normally 7 Sep–18 Oct in history | Options: "die T-42" as the bare cause | Why: an is/is-not against the same die's history is what a real 8D needs, and it stops the analysis from learning "new die id = cause".
- [Tanvi] Decision: ML-8815 runs 18 Nov 06:10 – 21 Nov 09:50 (4,270 good parts before the change, 604 suspect after) and is swapped for ML-8822 with no change in crack rate | Options: keep the Ask screen's 18–20 Nov range | Why: the brief requires the coil to overlap the defect window; the swap that changes nothing is the proof it isn't the cause.
- [Tanvi] Decision: Suspect range ends at the last part of Sat 21 Nov (line stops 22:00, T-42 pulled Sunday) | Options: a fix tool change on 21 Nov | Why: the Done screen says data ends 21 Nov 22:00 and tool changes are 16–20 Nov only.
- [Tanvi] Decision: The 164 warnings are free-text `cracked` from QC tablet app v4.2 (change log 12 Nov); 3 are background cracks before the window and 161 in it | Options: time-zone warnings | Why: matches the Validate screen value and gives the import a real mapping problem; QC stays in time order, so the screen's "rows 2,301–2,464" must change.
- [Tanvi] Decision: History = 13 weekly workbooks (15 Aug – 13 Nov), generated and git-ignored; only spec, scenario, answer key, expected validation, checksums and small broken fixtures are committed | Options: commit all files; one big history file | Why: blueprint asks for 3–6 months, full output is ~100 MB, and weekly files are how plants really send exports.
- [Tanvi] Decision: Generator deps proposed as a separate uv group `seed` (numpy, xlsxwriter, openpyxl read-only); scenario in TOML via stdlib | Options: pandas + openpyxl writer; Faker | Why: fast seeded generation, byte-stable xlsx with fixed properties, nothing extra in the runtime image, and no names to fake.
- [Tanvi] Decision: PressLog feeds two tables (production_events for who/when/tool, process_parameters for Force_kN unpivoted); Serials feeds completed + dispatched events | Options: tool and operator per part only by time join | Why: the spec's process_parameters DDL has no operator or tool column; mesdata is still an empty stub, so these column lists are proposals for the backend to confirm.
- [Director] Decision (7 Dec, approved by Swatantra): demo dataset spec v0.1 approved with: serial format BRK220-L3-0047812 everywhere (BR8001 retired); 13 weeks of history from 15 Aug (Done screen copy changes); demo QE user gets a new employee ID, OP29 stays the operator; Find cause shows 3 causes; dispatch and location are production_events rows (no 8th table); seed-only uv group with numpy, xlsxwriter, openpyxl | Why: Tanvi's recommendations; keeps the schema at 7 MES tables and the screens consistent with one answer key.
- [Tanvi] Decision: Spec v1.0 approved 7 Dec with all five recommended answers (BRK220-L3-####### serials, 13 weeks history from 15 Aug, demo QE user QE07, 3 causes on Find cause, dispatch as production_events rows at station SHIP) | Options: the alternatives in README section 7 | Why: Swatantra's approval via the coordinator.
- [Tanvi] Decision: History serials use a rev B label series (BRK220-L3-1007607…1084217) and rev C restarts at 0000001 on 13 Oct (CHG-L3-2026-0380) | Options: drop history to ~4 weeks; reuse serial numbers; non-contiguous week-47 serials | Why: the screens pin 0039218 as week 47's first serial, so only 39,217 numbers exist below it, but 13 weeks need ~116k parts; a revision change with a new label series is common on real lines and keeps every serial unique.
- [Tanvi] Decision: Returned A-shift serials changed from 0048395 / 0048602 to 0048297 / 0048341 (all 14 now on ML-8815) | Options: non-FIFO dispatch to keep the v0.1 serials | Why: oldest-first dispatch puts later parts in the warehouse, not at the customer; the coil is cleared instead by a same-shift comparison (A shift: ML-8815 17.6 % vs ML-8822 20.9 %).
- [Tanvi] Decision: check.py compares coils within one shift and inspector, not across shifts | Options: compare all post-change ML-8815 vs ML-8822 | Why: the naive comparison is confounded by OP29's low catch rate (8.8 % vs 19.0 %); the confound is kept in the data on purpose as an analysis trap.
- [Tanvi] Decision: Counts are placed by construction (segments pin serials to times; force and crack counts are adjusted to the pinned totals), never "draw and hope"; one PCG64 stream per table keyed by name | Options: rejection sampling until counts match | Why: same bytes every run, and changing one table doesn't reshuffle the others; `--verify` proves it.
- [Tanvi] Decision: Week-47 timestamps are written as DD-MM-YYYY text without a zone (zone comes from the template), the press-monitor CSV carries +05:30 | Options: Excel date cells | Why: matches the Map screen sample and what small plants export; it also keeps the bytes stable.
- [Tanvi] Decision: The broken variants are cut from a 100-part mini workbook (`broken/mini_clean.xlsx`), and b08 "uploaded twice" is a byte copy of it | Options: copy the full 2.6 MB week file | Why: fixtures stay at 376 KB in git and run fast in unit tests.
- [Kabir] Decision (7 Dec, T0.10): server components read through `lib/api/server.ts` (forwards `rq_session`, 401 → /sign-in); client components only write through `lib/api/client.ts` + `router.refresh()`; no client-state library | Options: SWR/React Query; Next route handlers proxying every call | Why: one origin via the existing /api rewrite keeps the cookie first-party, and gating the whole (app) group on `/auth/me` in its layout gives sign-in protection with one call.
- [Rohan] Decision: sign-in is one card (identifier + password, workspace field appears only for an employee ID) instead of the spec's three steps S01a/b/c | Options: build S01a workspace → S01b → S01c now | Why: Slice 0's done-when only needs a QE to sign in; the backend already takes all three in one request; the split screens can come with invites (no extra API work).
- [Rohan] Decision: NCR list shows only NCR, Title, Plant, Status, Created; "New NCR" is an inline title + plant form | Options: the Figma 13:1151 columns with blanks for Line/Complaint/Owner | Why: Ananya's rule from the kickoff, no empty columns; the full S09 form and columns arrive with Slice 2.
- [Rohan] Decision: no `focus-ring` utility on controls | Why: Signal already draws the ring on `:focus-visible`; the utility applies it permanently.
- [Kabir] Decision (T0.11): CI runs the same `database/roles/00_roles.sh` against a pgvector service on port 55432, so CI tests the real owner/app roles and forced RLS, not a superuser | Options: superuser test DB; testcontainers | Why: an RLS test run as a superuser proves nothing; reusing the script keeps local and CI identical.
- [Kabir] Decision (Slice 1): COPY into a `CREATE TEMP TABLE … ON COMMIT DROP` stage, then `INSERT … SELECT` into the MES table | Options: plain COPY; executemany INSERT | Why: Postgres refuses COPY into a table with RLS; the stage keeps COPY speed (≈2.4 s for 127,692 rows) while every row still passes the tenant/plant policy on insert.
- [Kabir] Decision (Slice 1): read workbooks with python-calamine | Options: openpyxl | Why: 0.5 s vs 3.9 s for the week-47 file; we only need values, not styles.
- [Kabir] Decision (Slice 1): upload checks the whole file at once and stores it in S3 (SeaweedFS locally, MemoryStore in tests); Load re-reads from the store and re-checks, synchronously in the request | Options: Redis worker; signed direct-to-S3 upload | Why: a week's export checks in <1 s and loads in ~2.5 s, so a queue adds parts without value for the pilot; re-checking on load means the stored file is the single source of truth. Revisit when an export passes ~10 s.
- [Kabir] Decision (Slice 1): MES tables are insert-only for the app role (UPDATE revoked); rollback deletes by `import_job_id` | Why: evidence rows must never change in place; an import is the unit of undo.
- [Rohan] Decision (Slice 1): Map is read-only (template detected + sheet → table list); editable mapping and saved per-tenant templates wait | Why: the pilot file has one known template; the Validate screen is where the QE's work is.
- [Rohan] Decision (Slice 1): Validate groups issues by level+sheet+column+problem ("rows 4,119–4,138", "164 rows, first row 1,336"); the full list is a client-side CSV | Why: 186 single-row lines bury the 4 real problems.
- [Director] Deferred from Slice 1: CSV files (b07, b12 return `csv_not_yet`), master lots / orphan serials (b09), editable mapping, Redis worker, direct-to-S3 upload.
- [Kabir] Decision (Slice 2): suggested suspect range = the shortest unbroken run holding every affected part; a run is the parts between two tool changes at one station, or one material lot. The QE confirms it or picks another candidate | Options: fixed time window around the first defect; AI-proposed range | Why: explainable in one sentence, deterministic (numbers from code), and on CC-2026-118 it gives exactly the answer key's 1,246 parts; listing the other runs (coil ML-8815 4,874) shows why the coil isn't the cause.
- [Kabir] Decision (Slice 2): the trace is computed on read while investigating, then the confirmed range and its counts are frozen as JSON on the NCR (`containment`) | Why: a later re-import must not change what was blocked or what the 8D cites.
- [Kabir] Decision (Slice 2): `mes_analyze()` SECURITY DEFINER (migration 0007) runs ANALYZE on the 5 MES tables after every load | Options: query hints / MATERIALIZED CTEs; wait for autovacuum | Why: on fresh tables the first trace took 112 s (planner thought they were empty) vs 0.4 s with stats; the app role can't ANALYZE on PG16. pg_stats hides RLS tables, so no cross-tenant values leak.
- [Kabir] Decision (Slice 2): audit events take `clock_timestamp()`, not transaction `now()` | Why: two events in one transaction (created → status_changed) tied and lost their order; the history panel needs it.
- [Kabir] Decision (Slice 2): TICK_CONTAINMENT = BLOCK_STOCK (do) or SIGN_HANDOVER (do) | Why: the spec matrix has no row for ticking floor tasks; supervisors run the floor, QEs tick the customer task.
- [Rohan] Decision (Slice 2): floor mode uses the normal sign-in until tablet enrolment + PIN (S01i) exists; demo supervisor SV04 | Why: devices.py is a stub and PIN sign-in is its own security piece; the done list needs ticks to show live, not the tablet login.
- [Rohan] Decision (Slice 2): "live" = polling (workspace 5 s while tasks are open, floor 10 s) | Options: SSE/WebSocket | Why: one plant, a handful of viewers; polling meets "shows within 5 s" with no new infra.
- [Rohan] Decision (Slice 2): NCR title is built from defect + part ("Cracked BRK-220"); no title field, matching Figma 6:290. Photos, editing a draft, and the investigation progress card ("4 of 4 steps") wait; the trace is fast enough to show at once.

## UI v2 · light-first rework (12 Dec)
- **Light is the default theme; Dark stays one click away** (sun/moon in the top bar, cookie `rq_theme`). *Why:* Swatantra asked for a calmer, lighter workspace for long sessions (design round 4).
- **Wash, Ink buttons and glass live in `src/styles/app.css`, not in Signal.** *Why:* Signal is never edited. Every colour is a Signal token or a `color-mix()` of one, so the raw-colour lint passes and both themes follow.
- **One `Button` / `buttonClass` in `components/ui/button.tsx`.** `features/ncr/ui.ts` and the import screens point at it. *Why:* every existing screen picks up Ink at once, with no per-screen restyle.
- **Real screens show only real fields.** Stage comes from status. There is no due date, owner, bell or copilot card until their slices ship. *Why:* a quality tool must not show made-up facts. The Figma sample values stay in the previews.
- **Find cause and Write 8D are design previews** at `/preview/8d/find-cause` and `/preview/8d/write-8d`, flagged "sample data" and noindex. *Why:* their backends don't exist yet, and the user wanted to see the v2 flow in code now.
- **"Ask the MES" is shown with aria-disabled and a "Soon" tag.** *Why:* it keeps the AI entry point from the design without a control that does nothing silently.
- **Top-bar search filters the NCR list** (`/ncrs?q=`, ⌘K focuses it). *Why:* it is the one search we can back with real data today.

## Raise NCR · affected parts come from the uploaded MES file (13 Dec)
- **Step 3 offers the plant's own rejects for the chosen defect** (`POST /ncrs/defect-rejects`: QC rows with result fail and the step 1 defect code). They're ticked, and the person confirms them, unticks outliers, or skips and types the serials. *Why:* the person just uploaded the data. Retyping serials that are already in it was the frustration. Confirming keeps a person deciding (Architects, Kiran).
- **Source is one import:** the one added in step 2 (`import_id`), else the plant's newest import with inspections. *Why:* "rejects in the file I just added" is what the user means. Mixing weeks would widen the trace (Vikram).
- **Path:** ncr.service → investigation.service → mesdata.service → trace. Read-only, inside `tenant_transaction`, with a plant check. No new table (Elena).
- **In the NCR flow, a file with no errors is added right after its check (`autoAdd`).** Continue waits while a file is being checked or added. *Why:* IMP-0004 (week 50) was checked but never added, so its serials stayed "unknown". The Imports page keeps its explicit button.

## The rest of the 8D: Find cause → Write 8D → Approve → Act and close (14 Dec, D-003)
- **Find cause is code only.** Factors are ranked by share of returned parts minus share of good parts, with a confound rule, and escape is ranked by inspector miss rate. Every factor cites its source rows. *Why:* the eval answer key (press force, T-42, OP29@ST30, with ML-8815 ruled out) has to come from data, not an LLM. It runs in 0.15 s on 2,813 parts.
- **AI writes only D2 and D4** (D-003). Sonnet 5.5 at effort high writes D4 (switched from Opus 5.5 on 14 Dec, about half the cost) and Haiku 5.5 at effort low writes D2. Person IDs and the customer name are masked before the call. Every sentence must cite N/F/R ids, and a sentence whose numbers aren't in its sources is removed and shown as "removed". *Why:* the AI is used only where it has to reason, and nothing it can't prove reaches the customer.
- **Gateway uses the Anthropic SDK with structured outputs (`output_config.format`), adaptive thinking, and the server-side refusal fallback (`fallbacks: "default"`) on the D4 model.** *Why:* Opus 5.5 rejects a forced `tool_choice` with a 400, and structured outputs guarantee schema-valid JSON. Every call is written to `llm_calls` (insert-only) and checked against a monthly token cap per tenant.
- **No LangChain/LangGraph for now.** Each AI step is a single structured call with code-controlled steps around it, so a graph framework adds dependencies without a loop to manage. Revisit for Slice 6 "Ask the MES" (multi-step tool use).
- **Approve is a separate role with no self-approval. Close needs at least one action and every action done with evidence.**
- **The 8D report is a PDF built server-side (reportlab, `GET /ncrs/{id}/report.pdf`).** Layout follows common 8D/VDA practice, simplified for the QE: an "8D at a glance" box (problem, contained, why it happened, why it wasn't caught, actions), then D1–D8 with the source of each section, actions with how each was verified, evidence rows behind confirmed causes, and sign-off. The web report shows the same box. *Why:* customers want a file, and one layout for screen and PDF avoids drift. Word export in the customer's template is still deferred (D-001).
- **Deferred:** change_log and operator_certification tables (OP29 is ranked from quality_results alone), D0 as its own section (containment covers it), and AI for D5/D7.

## NCR and 8D experience: one actions list, approval routing, paste the complaint (14 Dec)
- **One actions list.** In Write 8D, D5 and D6 are one card: each action has a kind, owner, due date and "how you'll check it worked" (`capa_actions.check`, migration 0010). While drafting, the D5 and D6 report text is built from the list (`source: "actions"`); typing D5/D6 returns 409 `from_actions`. Act and close starts with the same actions, and the PDF shows check · result. *Why:* QEs typed actions three times (D5 text, CAPA list, D6 text). Actions are added while drafting or after approval, not during review, so the approver sees a fixed list.
- **Approval routing.** NCR detail carries `approvers` (people in the plant who may approve, never the sender). Write 8D shows "Goes to …", and submit returns 409 `no_approver` when nobody can approve. Home and the NCR list are role-aware: a quality head's "Needs me" holds 8Ds to approve (not ones they sent), and a QE's includes "Write the 8D" (drafting was missing). *Why:* an 8D was sent in the second demo company, where no one could approve it.
- **Paste the complaint.** In Raise NCR step 1, Haiku 5.5 reads a pasted email into customer, reference, part, defect, description and serials (`POST /ncrs/read-complaint`, logged in llm_calls). The server drops any value not found word for word in the text, and the person reviews every field. *Why:* retyping the complaint was the slowest part of raising an NCR. A guess must never reach the record.

## 8D for any plant, step 1: fix wrong answers (17 Dec, plan `docs/plans/8d-any-plant.md`)
- **Text dates and numbers are never guessed** (`ingestion/formats.py`). A value with one possible reading is read that way; an unclear one follows the clear values in its file; if there are none, the person is asked once; if the file uses both forms, the unclear rows are errors. *Why:* `1,234` loaded as 1.234 with no warning, and wrong evidence is worse than a blocked file.
- **Changed from the plan:** a file with both date orders isn't rejected whole. Only its unclear rows are errors. *Why:* `20/11/2026` and `11/20/2026` are each certain on their own.
- **"-" and "." dates stay day first; only "/" is in doubt, and dashes elsewhere don't settle a "/" date.** *Why:* the template declares DD-MM-YYYY, and two systems in one export can differ. Step 5 moves this into each plant's saved layout. ISO dates and AM/PM are now read too.
- **The question is a status (`needs_answer`) on the import, with nothing preselected** (migration 0011, `POST /imports/{id}/format`, audited). The answer can be changed until the file is loaded. *Why:* a habit click would load wrong evidence.
- **A station with no recorded tool change gives no tool range.** *Why:* nothing bounds the run, so it was every part ever loaded for the line. Lots and ranges set by hand still work.
- **An escape cause names the NCR's defect.** *Why:* a burr 8D said the inspector "let cracked parts through".

## 8D for any plant, step 3: an 8D with no plant data (17 Dec, ADR-014)
- **Find cause by hand is three questions, one per screen:** what changed, was it the cause, why wasn't it caught. Nothing is ranked. *Why:* there is nothing to compare, and a score on a typed fact would look like evidence.
- **Returned lots are already in the blocked list and can't be removed there.** *Why:* the one lot known to be bad must never be left out.
- **"Fix this entry" withdraws the change and refills the form.** Not in the approved screens. *Why:* a typo in a tool number would otherwise stay in the 8D. Both steps stay in the history.
- **"Nothing changed? Add a cause yourself" sits under the six choices.** Not in the approved screens. *Why:* some defects have no change behind them (wear, a design fault), and that was a dead end.
- **The answer to "why wasn't it caught" is one box.** Its first sentence becomes the heading. *Why:* one field instead of two.
- **The mark shows the Employee ID (QE07), not the role.** *Why:* the rest of the app names people that way, and an auditor needs the person.
- **If an export later holds every typed serial, the NCR is traced instead.** *Why:* plant records beat typed ones (ADR-014).
- **By hand is offered only while the plant has no data.** *Why:* it must not become a way round tracing. Lots next to plant data come with step 6.
- **The floor view always uses the light logo.** *Why:* that page is always light, so the dark-theme logo had no visible name.

## 8D for any plant, step 4a: plant time zone (17 Dec)
- **A plant must have a time zone; there is no default** (migration 0013). Existing plants got India time. *Why:* a silent default is how every plant ended up on India time.
- **The plant's zone replaces the template's, and a file that writes its own offset still wins.** *Why:* the same export layout can come from two countries.
- **Clock-change nights warn and load.** A repeated time is read as the first one, a skipped time as an hour later. *Why:* one hour a year shouldn't block a file, but it can't be silent.
- **A hand-set range covers both copies of a repeated hour.** *Why:* blocking too much costs sorting; blocking too little ships bad parts (Ingrid's rule).
- **Screens show plant time, never the reader's.** *Why:* the log on the machine and the 8D must agree. The PDF and Word footers name the zone.
- **Screens that cover several plants use the first plant's zone for the date and greeting.** *Why:* one date is enough; each NCR and import still shows its own plant's time.
- **An action is late from the day after it is due, by the plant's calendar.** *Why:* in the Americas it turned late on the day it was due.

## 8D for any plant, step 4b: plant settings (17 Dec)
- **Limits and defect names are applied when data is read, not stored on it.** *Why:* the database refuses edits to plant records on purpose, and a wrong limit must be easy to correct.
- **A limit counts only in its own unit.** *Why:* 195 kN must never judge a value in newtons. The screen says when a limit isn't used.
- **No limits shows "no limits set", not 0.** *Why:* 0 reads as "every part is good".
- **An unexplained location counts as stock.** *Why:* sorting too much is cheaper than missing bad parts.
- **An unknown defect code loads as written.** *Why:* a new plant's first file should not be refused over a name. An admin names it once.
- **Two codes given the same name are one defect.** *Why:* "CRACKED" and "CRK-01" split the count otherwise. The screen says so before saving.
- **Staff IDs are masked by the plant's example, every ID in its data, and the common shapes.** *Why:* any one of them alone can miss somebody.
- **"1,100" is asked again, not guessed.** *Why:* it is 1100 in one country and 1.1 in another.

## 8D for any plant, step 5: match your columns (17 Dec)
- **The lot, quantity and machine columns of ADR-014 move to step 6, with the "lot quantity dropped" warning.** *Why:* nothing in step 5 uses them, and an unused column is a guess.
- **A layout is saved when its columns are answered, but a row is read back until one file has loaded.** *Why:* a corrected file shouldn't be matched twice, and nobody has confirmed it yet.
- **A layout and a file must cover each other both ways to match.** *Why:* a four-column layout sits whole inside a nine-column file and tied with the exact one.
- **The machine is stored as the station.** *Why:* the cause finder already compares stations; step 6 can split them.
- **A result word we don't know is refused; NG without a defect loads with a warning.** *Why:* a guessed pass would hide bad parts. A missing reason only makes the search harder.
- **Two lot columns are told apart by their header.** *Why:* resin and insert lots must not be compared with each other.
- **A part counts in its latest location only.** *Why:* a part that moved would be sorted twice.

## 8D for any plant, step 6: better tracing (18 Dec)
- **The plant data says whether a number is a lot or a part; the person isn't asked.** *Why:* the same box takes both, and a wrong answer would count one lot as one piece.
- **A lot that ran across a tool change used both tools.** *Why:* its row names only the first. Counted once, the new tool looked absent from a bad lot, and a resin that changed the same morning ranked first.
- **Below 3 returned or 10 good lots, differences are listed without a score, and nothing is ruled out.** *Why:* with 2 bad lots out of 7, a chance match is 1 in 21, and a file holds dozens of factors.
- **Lots are compared with the 30 days before them.** *Why:* a lot is one observation, so the same length of time holds too few.
- **A run is worth showing when it holds 60% of the returned parts, and at least two.** *Why:* fewer is more likely chance. It is never preselected.
- **Choosing such a run needs a reason, and D3 prints it with the parts that don't fit.** *Why:* the customer will ask about them.
- **A station whose tool changes name no machine gets no tool range when it has several machines.** *Why:* nobody can tell whose tool it was.
- **`tool_position` from ADR-014 is not built.** *Why:* no file we have names one, and an unused column is a guess.
- **The partial-match screen was built without a design round.** *Why:* Swatantra asked for the remaining steps to be finished. It reuses the approved range list, and he should look at it.

## 8D for any plant, step 7: customer-ready 8D (18 Dec)
- **Every photo is decoded and saved again as a JPEG of at most 1,600 pixels.** *Why:* phones write the location into a photo, and a customer would receive it. It also proves the file is a picture.
- **Removing a photo deletes it for good; the history keeps its caption.** *Why:* a photo can show a person who never agreed to it.
- **Photos go to D2, D3 and D4 until the 8D is sent, and to D6 once it is approved.** *Why:* what was approved must not change, but the fix is only photographed afterwards.
- **People who can change the 8D add photos; a supervisor who only raises NCRs can't yet.** *Why:* thinnest slice. Floor photos need a tablet screen first.
- **The 5-Why is stored as rows, apart from the D4 text.** *Why:* the app, PDF, Word file and form each lay it out differently. Inside the text it would have to be retyped.
- **A why a person changes loses its sources.** *Why:* nobody checked the new words against those records.
- **The customer form is a Word file with `{{fields}}`, and code only fills it.** *Why:* every customer has their own form. The next one should need typing, not code.
- **The form is our own generic one.** *Why:* no customer has given us theirs. Uploading a form per customer waits for the first real one.

## 8D for any plant, step 8: deadlines and reminders (18 Dec)
- **Late starts the day after the due date, on the plant's calendar.** *Why:* the server's date is wrong for part of every day in India.
- **An 8D stops being late once it is approved.** *Why:* the customer's date is for the report. Open fixes have their own dates.
- **Anyone who works on the NCR can move the customer's date, and the history keeps both dates.** *Why:* customers do extend it, and a hidden change would hide a missed date.
- **The owner stays a typed name, with an optional email.** *Why:* many owners are suppliers or a toolroom without an account.
- **No email means no reminder; nobody else is emailed instead.** *Why:* the late list already shows it, and an unexpected email teaches people to ignore them.
- **First late day, then every 7 days.** *Why:* daily emails get filtered.
- **The email never names the customer, the part or the cause.** *Why:* it can leave the company.
- **The job acts for one named workspace and finds its plants through their members.** *Why:* it needs no new way around the isolation between companies.
- **Email is off until `SMTP_URL` is set, and no schedule is installed.** *Why:* sending needs an account and a sender address that only Swatantra can choose.
- **Built without a design round.** *Why:* the same as step 6; it reuses existing parts, and he should look at it.

## SPC drift warnings, backend (20 Dec)
- **The check reads the whole plant again after every load and rollback.** *Why:* files arrive late and out of order. Reading everything gives one answer whatever the order, and takes about 1.4 seconds on the demo plant's 75,000 values.
- **"Check needed" is saved in the same transaction as the load, and opening the drift page picks up a lost check.** *Why:* a restart between the two would otherwise lose a warning, and it needs no extra running program.
- **Each part number at each machine has its own normal.** *Why:* two part types on one press have different forces, and mixed they look like jumps.
- **A drift that a tool change doesn't stop stays one warning.** *Why:* the first version made three warnings of one worn punch. One problem must be one line on the screen.
- **Marking a warning as checked makes the current values the new normal.** *Why:* otherwise the next file brings the same warning back, and people stop reading them.
- **A drift that ended more than 14 days before the newest data isn't reported.** *Why:* the first load of an old file would bury the engineer in history.
- **One email holds everything new for that plant, and a failed email is tried at the next check.** *Why:* one upload, one email. The row per person and warning is what stops a second one.
- **The chart is saved with the warning.** *Why:* a checked warning must still show what the engineer saw, also after a rollback.

## SPC drift warnings, screens (21 Dec)
- **Raise an NCR from a warning fills in the plant, part number, a description in the email's words, and only the parts outside the limits (500 at most).** *Why:* good parts don't belong on an NCR, and an NCR holds 500 serials.
- **The NCR is named after the warning when no defect is chosen ("Press force at OP30 is creeping up").** *Why:* "Defect on PH-7" says nothing.
- **Creating that NCR checks off the warning with the NCR linked; if that call fails the warning just stays open.** *Why:* the NCR matters more, and an open warning is safe.
- **The answers in Raise an NCR are kept per warning.** *Why:* they must not mix with an NCR someone left half done.
- **The list sends only a thinned chart (60 points); one warning sends the whole one (240).** *Why:* the small picture needs only its shape.
- **When the part records name no tool, a tool run takes its tool from the tool-change file.** *Why:* the trace page crashed on such plants (found while walking the drift screens); test `test_an_ncr_raised_from_a_warning_can_be_traced`.

## SPC drift warnings, Kavya's walkthrough (21 Dec)
- Walkthrough passed on a test copy with fake data; the report is `docs/plans/spc-drift-walkthrough.md`. Why: done-when 7 of the plan.
- The press-force NCR range issue is logged, not fixed here. Why: what range an NCR from a drift should take is a quality-method call for Ingrid, not a screen fix.
- Fixed: an NCR raised from a drift warning suggests the range "every part since the drift began" first; the tool runs stay as other choices. Why: Kavya's walkthrough; a tool near the drift may not touch the measurement that drifted, and the drift's start is the evidence the engineer acted on.
- The NCR module looks the warning up through `drift.service.raised_as`, imported inside the function. Why: drift already imports the NCR service, so a top-level import would loop; this keeps "only another module's service".

## 21 Dec 2026 · Supplier quality, backend (D-014)
- Drift closed out: ADR-018 written, `docs/plans/spc-drift.md` marked built. Why: Architects' order, paperwork before the next app.
- PPM counts the pieces **reported** on supplier-cause NCRs (6 for CC-2026-135), not the suspect range (2,981). Why: a suspect part isn't a bad part; PPM against a supplier must be parts that failed.
- Parts built = distinct serials in `material_consumption` per trimmed supplier code; a lot unit counts its pieces from the newest export. Why: the 19 Dec double-load learning; the files carry "SUP-N02 " with a trailing space on purpose.
- Marking a supplier needs `INVESTIGATE_8D` or `SUPPLIER_COMPLAINTS` (do), not `RAISE_NCR`. Options: anyone who can raise an NCR (the plan's first wording). Why: every role but auditor can raise an NCR, so a supervisor could blame a supplier; blame belongs with the 8D investigator.
- `supplier_code` is a column on `ncrs` (migration 0021), no new table. Why: one supplier per NCR covers every planted case; a table waits for a real NCR with two.
- Module `supplier_quality` has no tables; it reads `mesdata.service` and `ncr.service` only.
- Screens not built. Why: Swatantra's rule, every screen is designed in Figma and approved before it is built.

- 22 Dec 2026 · Rlabs Studio 1.1 to 1.3 [Aman, Sara, Naina, Ravi]:
  - Findings are worked out on reading, not stored | Why: a better rule shows at once on every saved version.
  - A saved version can't be changed: the app role has no update or delete on `studio_versions` | Why: ADR-020; compare and approval need it.
  - Studio's colours are new values for Signal's names on pages with `.studio` | Why: buttons and cards stay the shared ones, and Signal is untouched.
  - The Home box finds a station by words; it doesn't use AI, so it doesn't promise it. Change and Compare say "Coming next".
  - "Next step" walks a person through a process one step at a time | Why: Swatantra wants nobody confused.
  - Dashboard shows only sections a person can use.
- 22 Dec 2026 · Studio welcome [Aman, Naina]: "seen" is kept per person on the server (`studio_people`, migration 0023), not in the browser | Why: "one time only" must hold on every computer. It is saved when the animation starts, so a reload in the middle doesn't replay it. If the server can't be asked, Home opens without it.

- 23 Dec 2026 · Studio Compare, slice 1.5 [Aman, Sara, Naina, Ravi]:
  - The replay walks the real graph of any station, not only ST40. What it can't know is counted and shown under "to check"; the verdict is then never a plain "same" | Why: ADR-020.
  - **Differs from Figma screen 10:** after an upgrade that moved a query, the design says "Same result". The app says all parts end the same way *and* asks to check the query, because one recorded reading was used for both versions.
  - The reasons are written by code, so they carry no AI mark (Figma shows one).
  - Past parts come from a CSV per station, 50,000 at most; the newest file counts.
- 23 Dec 2026 · Links and UX, both sections [Maya, Zara, Ravi, Naina]:
  - `apiGet` sends a 403 to `/no-access`, which names what the role doesn't include | Why: "check your connection" sent people looking for a fault that wasn't there.
  - Sample-data previews (`/preview/8d/*`) are closed in production | Why: they look like a real NCR.
