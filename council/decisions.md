# Council decisions (append only)

## D-001 8D / CAPA v1 scope for Gate 4 — 2026-12-07
**Decision (by Swatantra):** adopt the "pilot cut" for the 8D / CAPA Copilot v1.
**Council recommendation:** pilot cut (agreed by Vikram and Ananya; Elena's controls kept; Rehan and Meher neutral).
**Options considered:** A pilot cut | B spec tab 13 as approved (staging + prod, LangGraph, Langfuse, past cases, full verify loop) | C middle path (keep LangGraph and past cases, drop staging and Langfuse)
**What changes from spec tab 13:**
- One environment in AWS Mumbai (managed Postgres, containers); staging and Terraform move to Q3 2027.
- AI runs as a plain Python pipeline behind `ai_gateway`; LangGraph deferred (ADR-004 to be superseded).
- Langfuse deferred; every LLM call is traced to the Postgres `llm_calls` table that the eval runner reads (ADR-009 to be superseded).
- "Similar past 8Ds" retrieval cut from v1; offered to pilots as a services import of 10–20 closed 8Ds.
- D6–D8 verification loop cut: CAPA is a task list with owners and due dates; the quality head closes.
- Added: export of the 8D to the customer's template (Word / PDF).
- Kept: forced RLS, audit, numbers from code, cited drafts, citation check, 30-case eval set, approval with no self-approval, basic Ask the MES (last slice; may slip after Gate 4 without blocking it).
**Why:**
- A part-time founder can't build 16 modules, two environments and two extra frameworks in 30 days and still sell.
- A pilot needs three things: load the export, trust the cited draft, pass IT review. None needs staging, graph orchestration or a trace product.
- Changing now is cheap: ADR-004 to 011 are empty and the backend is ~1,470 lines.
**Risks and what would change our mind:** a pilot that requires a staging environment or on-prem; drafts that need multi-step agent loops to reach the eval target.
**Next actions:** update ADR-004/009/010/011 and note D-001 on spec tab 13 → Swatantra → 13 Dec · re-cut slice plan → Chair → 7 Dec (done: `docs/plans/8d-capa-v1.md`).

## D-002 "The R Labs Contributors" owner-only console — 2026-12-08
**Decision (by Swatantra):** build it, starting after Slice 0 lands (from 13 Dec), timeboxed to 2 days.
**Council recommendation:** as decided (session `sessions/2026-12-08-contributors.md`).
**Scope v1:** one roster of AI and human contributors; teams; add, move and retire (soft) members; activity log; seeded with the current 20 agents in 5 teams. Owner = user ID in server config, not a role; 404 for everyone else; step-up re-auth every 10 min; separate `platform` schema with forced RLS; never reads tenant data.
**Out of v1:** syncing agent briefs to plugin files, human access to customer tenants, performance and cost tracking.
**Why:** useful operating tool for a one-person company that grows into the org chart, but it earns no revenue, so it must not delay Gate 4.
**Next actions:** Design Squad screens → 13 Dec · Dev Squad C0 gate + C1 schema, then C2 API and C3 UI → 13–15 Dec.

### 13 Dec · Raise NCR: where "affected parts" come from after an MES upload (Vikram, Kiran, Elena)
**Decision:** step 3 offers the uploaded file's inspection rejects that match the step 1 defect code. They're pre-ticked, and the user confirms them before they become the NCR's serials. Complaint serials can still be typed. **Disagreement kept visible:** these are parts the plant caught in house, not the customer's returned parts. Ingrid's caveat stands: the list shows when each was found, so outliers can be unticked. **Owner:** developers-team (built 13 Dec).

## D-003 The rest of the 8D app, and where AI thinks — 2026-12-14
**Decision (by Swatantra):** Architects' order; Anthropic API direct behind `ai_gateway`; v1 AI = D4 root cause + D2 problem statement only.
**Council recommendation:** as decided (session `sessions/2026-12-14-8d-rest-and-ai.md`).
**Order:** Slice 3 Find cause (code only) → 4a AI D4 root cause (cited, eval-gated) → 4b AI D2 → Slice 5 approve / CAPA / export → Slice 6 Ask the MES (may slip).
**Out of v1 (Swatantra chose not to):** AI D5 corrective actions, AI reviewer before approval, AI D7 prevent recurrence. D5–D8 are written by people.
**Kept (Elena):** IDs and customer names masked before any call; no-retention provider terms; per-tenant cost cap and AI-off switch; every accept/edit/delete of an AI sentence audited with the model name; AI never changes a record's state.
**Disagreement kept visible:** Elena preferred an India-region provider; the gateway keeps that a config change before the first pilot.
**Next actions:** Developers team build plan for Slice 3 → 14 Dec · Swatantra adds `LLM_API_KEY` to `.env` before Slice 4a.

## D-004 What "complete" means for NCR and 8D v1 — 2026-12-16
**Asked by Swatantra:** check whether the 8D app is complete and finish what is missing. Seats: Vikram, Kiran, Elena.
**Built:** finish a saved draft, and fix the complaint or serials until the range is confirmed (same guided flow, same NCR number) · D3 follows the containment tasks · History on every step, read from the audit trail · Word download next to the PDF · a test of the whole flow from draft to closed.
**New rule (Elena):** an NCR can't close while a containment task is open. Why: the 8D would tell the customer the parts are contained while suspect stock is still unsorted. D-001 only asked for every action to be done.
**After containment the complaint and serials are frozen.** Why: the suspect range and the causes were computed from them.
**Word is our own layout, not a customer's template.** Why: no customer has given us one yet; it comes with the first pilot.
**Still open:** an LLM key (without it AI drafting is off and people write D2 and D4) · the eval set has 1 of 30 cases and no runner · an NCR whose parts share no tool or lot couldn't be contained (done the same day: D-005).

## D-005 Set the suspect range by hand — 2026-12-16
**Decision (by Swatantra):** build it, first of the eight suggested additions.
**Built:** when no tool run or lot holds every affected part (or none of the suggested ranges is right), the engineer sets the range by two times or two serials, sees what it would block, gives a reason and blocks it. The numbers still come from code.
**A range that leaves an affected part out is refused.** Why: it would let suspect stock ship.
**The reason is required and goes into D3, the History and the audit trail.** Why: with no tool or lot behind the range, the customer will ask.
**Also built: a cause added by hand in Find cause.** Why: parts with nothing in common often have no factor in the plant data, so without it the dead end only moved one step. The data is ranked first, the cause is marked "Added by hand" and never gets a score, and ranking again keeps it.
**Still open:** affected parts from two lines still need one NCR per line.

## D-006 8D for any plant: setup, not new code — 2026-12-17
**Decision (by Swatantra):** the 8-step plan and its "not now" list (`docs/plans/8d-any-plant.md`), and the design for parts, lots and machines (`docs/adr/ADR-014-parts-lots-and-machines.md`).
**Why:** the app only worked for the demo plant: one file layout, one number per part, and no 8D without plant data. There is no client data yet, so varied fake plants stand in for it.
**Accepted trade-offs:** a lot is suspect as a whole; the newest export of a lot counts; no full "units" table for now.
**Disagreement kept visible:** Vikram wanted column matching before the no-data 8D, because finding causes from data is why clients pay. Step 5 can't slip.
**Next actions:** Designers draw the step 3 screens, Swatantra reviews them, then Developers build · reset the 6 January date after step 3.

## 17 Dec 2026 · Plant settings and new dates (Swatantra)
- **ADR-015 approved.** Only the time zone is required, and the plant's own file fills most of the rest.
- **6 January is replaced by two dates.** 8 January: three fake plants each close an 8D. 22 January: Elena's gate passed, so a real file can be uploaded. *Why:* the old date was written for the demo plant.

## 18 Dec 2026 · 8D for any plant: all 8 steps built
- **The plan's test is met:** three fake plants (no data, lots only, full data) each take a complaint to a closed 8D with no code change.
- **Live: steps 1 to 5. Built, not live: 6, 7 and 8.** Swatantra decides when, after looking at the new screens.
- **No real client file yet.** Elena's gate of 22 January still stands, and its backup must include photos and imported files, which are stored outside the database.

## 19 Dec 2026 · Report wording fixed during the screen review
- **A plant without a line never sees one.** "Not given" stays in the trace data, which needs a value, and is dropped before any reader sees it. *Why:* customers read the report.
- **The 8D summary takes a missing cause from the end of the accepted 5-Why.** A confirmed cause still comes first, and an unaccepted 5-Why is never used. Screen, PDF and Word follow the same rule.
- **Act and close says how many fixes are late**, not a "next" date that has passed.

## 19 Dec 2026 · 8D for any plant is live, steps 1 to 8 (Swatantra)
- **Steps 6, 7 and 8 went live** after the screen review and three wording fixes. *Why now:* they only add to the database, so the old site kept working during the switch.
- **The live API runs from its own copy of the released code** (`~/ruveqalabs-backups/live`), not from the working folder. *Why:* unfinished work in the folder can't break the live site after a restart.
- **Reminder emails stay off** until a mail account, a sender address and a daily run exist.

## D-007 Traceability Q&A is the next application: plan first — 2026-12-19
**Decision (by Swatantra):** write the plan for the basic version now, before a pilot plant uses the 8D. This sets aside the 6 Dec build plan's pilot-first rule for this version only.
**Why:** the 8D flow is live, the basic version was always slice 6 of the first release (D-001, D-003), and it needs no new kind of data.
**Plan approved by Swatantra the same day:** `docs/plans/traceability-qa.md` and ADR-016, with six fixed questions instead of the AI-written database searches in spec tab 10. *Why:* every answer can be tested against an answer key, and the AI never reaches the database. *Given up:* range of questions.
**Disagreement kept visible:** no plant has asked for this yet, so Kiran wants a stop and review after the basic version.
**Still first:** Elena's gate of 22 January. Fake data only until it passes.

## D-008 Rlabs Studio goes on the roadmap as "later", with human approval before production — 2026-12-20
**Decision (by Swatantra):** add Rlabs Studio to the roadmap as "later". No change reaches a production server until an architect or a named head approves it.
**Why later:** the 8D pilot dates come first (8 and 22 January), there are no clients yet, and the contract check is still open.
**Why the approval rule:** Studio would change how a station runs, so a wrong change could stop a line or pass a bad part.
**Options rejected:** build it now (a second product puts the first at risk); replace the whole MES (years of work); drop it (the problem is real, and the link from 8D to station check could set it apart).
**Scope and start conditions:** `council/roadmap.md`, "Later".
**Open, settle when the design starts:** who the approver is at each plant, whether a second approver is needed for safety-related stations, and what happens in an emergency.

## D-009 One Quality agent for everything about quality — 2026-12-20
**Decision (by Swatantra):** a Quality agent in the bottom right corner within Quality Intelligence, with the whole quality knowledge base, and each person's chats saved. The Traceability screen stays.
**Where it shows now:** the NCR and 8D pages. The Quality Intelligence page has a Traceability card instead, which opens the same chat (`design-squad/quality-intelligence-dashboard/decisions.md`, 34).
**How (Vikram, Elena):** ADR-017. The six counting questions keep their tested searches. Every other sentence must name a source that code checks.
**Still open:** Elena's review before real plant data, because masked NCR text now goes to the AI; and how long saved chats are kept.

## D-010 Everyday language in the Quality agent, and what to improve next — 2026-12-20
**Asked by Swatantra:** people should be able to type anything in simple words, "hey" and "bye" included, with the MES and Architects teams testing it together.
**Done:** small talk gets short fixed replies; eight faults found by Ingrid and Kavya are fixed.
**List, owners and disagreements:** `docs/plans/quality-agent-improvements.md`. First: Elena's review before real plant data, then real engineers trying it.

## D-011 The quality engineers' five suggestions: two now, one next, two later — 2026-12-20
**Asked by Swatantra:** are Ingrid's and Kavya's suggestions good enough to do, or should we skip them?
**Now (built the same day):** download the parts list as Excel; "which parts failed?" without days takes the last 7 days of data and says so.
**Next, changed:** raise an NCR from an answer. Failed parts are filled in for the engineer to check; a lot answer carries only the lot number. *Why:* traced parts are suspect, not bad, and an NCR takes 500 serials at most.
**Later:** a "This is wrong" button before the first pilot; top defects and trend wait for the five quality engineer interviews.
**Elena's conditions for the download:** only for people who can already see the parts, every download recorded, no operator names.
**First if time is tight:** Elena's gate of 22 January.

## D-012 SPC drift warnings is the next application, with email in the first version — 2026-12-20
**Decision (by Swatantra):** build more applications before testing in a real factory, and alert quality engineers by email from the first version.
**Next application:** SPC drift warnings. *Why:* the 6 Dec build plan already has it after Traceability, and the measurements are already loaded. This sets aside "second module by pilot pull" in the roadmap.
**Email was planned as the second step; Swatantra moved it to the first.** *Why:* it is the easiest way to reach a quality engineer. It can go out right after an upload, so it needs no daily job.
**Elena's conditions:** no part numbers, customers or operators in an email; her security check still comes before real plant data.
**Plan:** `docs/plans/spc-drift.md`, waiting for approval.

## D-013 MFA is built last, as its own block — 2026-12-21
**Decision (by Swatantra):** the second sign-in check (MFA) for office roles is designed and built last, not now.
*Why:* it is a crucial part of the auth system and needs several focused hours; it should not be squeezed between other work.
**Effect on Elena's gate (22 Jan):** MFA stays on the gate, scheduled as the final block before 22 Jan. The other gate items go first.

## D-014 Supplier quality is the next application; gate work runs alongside — 2026-12-21
**Decision (Architects team, on Swatantra's ask to "decide the further plan"):** the fourth application is Supplier quality, first version: per supplier, lots used, parts built, supplier-cause NCRs and PPM, from plant data and NCRs. No AI, no email, no supplier logins. Plan: `docs/plans/supplier-quality.md`.
*Options:* PFMEA gap finder (needs a new upload type and heavy AI matching); Cp/Cpk on drift (a follow-up, not an application); freezing features until 22 Jan (goes against D-012).
*Why:* it reuses data we already hold (`material_consumption.supplier_code`, NCRs) and an existing permission (`SUPPLIER_COMPLAINTS`), and it is next on the portal list.
**Blame rule (Kiran, Elena):** a supplier counts against an NCR only when an engineer marks it; the app only suggests.
**One task per team, in this order:**
- Developers: close Drift warnings first (ADR-018, mark `docs/plans/spc-drift.md` as built), then build Supplier quality.
- MES (Tanvi, Ingrid): the supplier answer key on the demo data.
- Deployment (Yash): nightly backup on the Mac and one tested restore, written into `docs/runbooks/restore.md`. Free; no new hosting.
- Vision AI (Aditi): AI test set from 1 case to 30 before any new AI feature.
- MFA stays last (D-013).

## D-015 "Hosting in the client's region" waits for the first real client — 2026-12-21
**Decision (Architects team):** no hosting move or spending now. The item stays on Elena's gate and must be settled by Swatantra before the first real client file is uploaded, not before a fixed date.
*Why:* Swatantra keeps the backend on his Mac with nothing paid, and under D-012 there is no real-factory test until more applications exist; real client data is what makes this item binding. Choosing hosting means spending money, which is his decision.
*Disagreement left visible:* Vikram wanted the choice made this week so the 22 Jan date stays real; Elena and Kiran held that 22 Jan only matters once a client file is coming.

## D-016 No new application now: ship, then pass Elena's gate — 2026-12-21
**Decision (by Swatantra, on the Architects team's review):** no fifth application yet. Finish the open tasks first.
*Why:* four applications are built and none has been used outside; 5 of 7 gate items are open with 32 days to 22 Jan; 42 commits are not on `main`; discovery calls are at 0 of 15.
**Order:** merge `feat/any-plant` into `main` (the publish hold in `frontend/vercel.json` stays; going live is done together with Swatantra) → nightly backup and a tested restore → error alerts → fill in the 7 runbooks → AI test set from 1 case to 30 → MFA last (D-013).
**Next application:** chosen after the gate passes and the first quality engineer interviews are in.
*Disagreement left visible:* Vikram would allow a small fifth application alongside the gate work; Kiran, Elena and Nikhil said no.

## D-017 D-016 items 1 to 5 done; how each was done — 2026-12-22
**By:** Architects team, on Swatantra's ask to "complete from 1 to 5". MFA stays last (D-013).
**Order changed (merge last, not first):** items 2–5 change code, so one full test run on the finished branch proves everything; merging first would have needed two runs of ~25 minutes.
**2 Backup:** nightly at 02:30 by launchd, database dumped inside the Postgres container (the Mac's pg_dump 15 cannot read Postgres 16) plus the S3 volume, 14 kept, in `~/ruveqalabs-backups/nightly`. *Why launchd:* it runs a missed job on wake, and the Mac sleeps. The script is copied out of the repo because macOS blocks background jobs from reading ~/Desktop. Restore tested into a scratch database: all 31 tables and 481,066 rows match live, forced RLS on 29 tables.
**3 Alerts:** two parts. The API emails one alert per kind of error per 15 minutes, with only the error type, the route with IDs hidden and the request ID (*why:* error messages can carry part numbers and names). A watcher on the Mac checks Docker, API, tunnel and backup age every 5 minutes and shows a macOS notification on change. *Free, nothing new hosted.* **Gap:** emails go out only once `SMTP_URL` and `ALERT_EMAIL` are set; neither is set today.
**4 Runbooks:** all 7 written from how the system really runs (Mac, quick tunnel, Vercel hold), plus `error-alert.md`. **Gap:** onboarding and offboarding a tenant have no script; the runbooks give the manual steps and say so.
**5 Test set:** 29 simulated plants (each one planted cause, expected answer written from it) + BRK-220 = 30. Find cause right on 26 of 29, gate 80% passed; runs in CI in 2 s. *Why simulated:* a plant per case by hand would take weeks; a seeded simulator gives exact answer keys. **Not done:** the AI wording (D4 sentences with citations) is not scored on these cases; that needs the real model (cost) and goes to Aditi.
**Found, for the Developers team:** (a) an inspector who lets parts through is only found through the returned sample; (b) part plants have no minimum sample, so a chance shift split with 4 returned parts gets ranked. Cases 018, 019, 026 stay failing until fixed in `investigation/causes.py`.
**Seen while checking:** the live API on :8010 and the tunnel are down (since 21 Dec). The watcher reports it. Not restarted: going live is done with Swatantra.

## D-018 Find cause: a chance check, and inspector escapes judged against the others — 2026-12-22
**Decision (by Swatantra: "Fix cause ranking"; method by the Architects team):** two rules added to `investigation/causes.py`.
- **Chance check:** a factor on parts is ranked only if its share of bad parts would come up by chance less than 1 in 1,000 times. *Why 1 in 1,000:* a file holds dozens of factors, so 1 in 20 would find a false cause in most NCRs; in the 29 cases real causes sit below 1 in 10^15 and the false one at 1 in 22, so the line has a wide margin.
- **Escapes:** an inspector is named when they passed at least 3 returned parts and their share of passed bad parts is above the others' at that station by more than chance (1 in 100). Replaces the fixed 30-point gap, which never fires when most bad parts are caught in-house.
**Result:** 29 of 29 cases right; no inspector blamed wrongly in any case. Unit tests added that fail on the old rules.
**Cases 018 and 019 changed from 12 to 25 returned parts.** *Why:* at 12 the weak inspector's numbers match ordinary inspectors' (p about 0.04 in four cases), so the expectation could not be met by any method without blaming innocent people. Kiran: the product should say nothing about an inspector on a small complaint, and now does.
*Disagreement left visible:* Nikhil wanted the AI wording scored before this fix, so the AI is measured on the old ranking too; Swatantra chose the fix first.

## D-019 The AI's D4 draft is scored on the 29 simulated cases — 2026-12-22
**Decision (by Swatantra: "Score the AI"; method by Nikhil, Elena):** a runner (`evals/runner/ai_d4.py`) drafts D4 for every simulated case through the app's own path: ranking, facts and finding ids, masking, the D4 prompt and the exact gateway request (both moved into functions so the eval cannot drift from the app; behaviour unchanged, 260 tests pass).
**Right means:** the cause's finding is cited under "why it happened"; no decoy or ruled-out factor is cited as a cause; an expected escape is cited; no cause claimed when none was found; "too few lots" said as uncertain; no blame on a person.
**Result:** 29 of 29 right with `claude-sonnet-5-5`; 2 of 293 sentences dropped by the app's check; half the drafts within 10 s; **$0.52 for all 29** ($0.018 each, measured). A person read the drafts, not only the score.
**Gate item "AI test set passing": met on the simulated cases.** Not covered: case 001 (needs the database), D2, and real plant data.
**Found:** (a) the number check reads digits in names like "T-24" as numbers and dropped one true sentence; (b) the facts given to the AI don't say how many parts were caught in house, so "26 bad parts vs 4 returned" can't be explained. Both small; for the Developers team.

## D-020 Quality tools first, then link them, then the rest — 2026-12-22
**Decision (by Swatantra):** build more quality tools now; link them together after; then fix the other things. This sets aside D-016's "no new application now".
**Waits until then:** MFA (D-013), the client onboarding script, the two small AI fixes (D-019), alert emails (SMTP), the joint go-live.
*Elena's note, left visible:* no real client file before MFA and hosting are settled; fake data only until then. Nothing in this decision changes that.

## D-021 Process capability: answer key and rules built — 2026-12-22
**Done (tasks 1 and 2 of `docs/plans/process-capability.md`, approved by Arjun on Swatantra's instruction):** `evals/runner/capability_key.py` writes `evals/capability/answer_key.json` from `demo_brk220/scenario.toml` with textbook formulas, never the app's code. `analytics/capability.py` is the pure calculation; 14 unit tests pass against the key and 9 hand-made cases (centred, off centre, wide, one limit, no limits, too few, tool change, not bell-shaped, weekly trend).
**Rules decided:** short-term spread pooled within groups of 25 (the drift module's groups, so a tool change starts a new row); long-term spread worked out exactly from the groups, so no raw values are read; "off centre" means centring alone would lift the colour; colour not checked in the key within 0.05 of 1.33 / 1.67 (sampling alone flips it).
**Why next to the drift rules:** same groups, same module, one read through `mesdata`'s service; no new tables.
**Corrected:** the plan's first example said Cpk 0.24 for ST20 on T-42; the key says 0.13 (the drift's average, not its start).
**Next:** task 3, the Figma screens, which need Swatantra's own approval.

## D-022 Process capability built: service, API and screens — 2026-12-22
**Done (tasks 4 and 5 of `docs/plans/process-capability.md`, screens approved by Swatantra):** `capability` module (`GET /capability`, `/capability/{id}`, `/capability/download.csv`, audited) reading `mesdata` and `masterdata` through their services; no new tables. Screens at `/quality/capability` with a tile in Quality Intelligence, built 1:1 from Figma, checked in the browser in light and dark.
**Checked against the planted key (integration test):** every key row within ±0.10; ST20 gives two rows (T-41 below target, T-42 not capable, off centre near the upper limit); ST10 on B-07 dips red in week 49; 529 planted parts above 195 kN, the app counts 518–529 depending on the window; another company sees nothing; a supplier quality engineer is refused; the download is recorded.
**Changed from the plan:** the period is "last 4 weeks / 13 weeks / all" (`weeks`), not free from/to dates: the same three choices as the screens, and nothing to type on a plant tablet.
**Rules added:** colour follows the rounded number (1.668 shows 1.67 and is green); histogram bars start on the lower limit with a width that divides the limits' span, so no bar straddles a limit.
**Speed, met 22 Dec:** on the demo plant (MNS, 114k measurements, timed in the service, 4 runs each) the list now takes 0.63–0.74 s (was 0.8–1.4 s) and a detail page 0.72–0.98 s (was 0.9–1.6 s); every number on both is unchanged (same output, byte for byte, and the planted-key test passes). How: the shared plant-data read now finds repeated values by sorting text keys bytewise (`COLLATE "C"`), which keeps the same rows; the averages then group in that order without a second full sort; and one-series reads (histogram, parts) sort the part number first. Drift uses the same read, so it gains too (not timed; its tests pass unchanged). No index or migration, and no cache: deduplicating before joining the part number confused the planner (JIT, slower), so it was dropped. Headroom on a detail page is small; if plants grow, cache the averages per plant keyed on the newest import.

## D-023 Defect Pareto: plan approved, answer key and rules built — 2026-12-22
**Decision (by Swatantra: "Approve the plan"):** `docs/plans/defect-pareto.md` as written: in-house inspection rejects by defect, station, line and part number; our code, no AI, read only; no split by shift, operator or inspector; parts not rows, the later load wins; "rising" means at least twice the earlier weeks' rate and at least 5 more parts, with two earlier weeks; visible to everyone with view access to 8D investigations.
**Done (tasks 1 and 2):** `evals/runner/pareto_key.py` writes `evals/pareto/answer_key.json` from the generator settings only (`demo_brk220/scenario.toml`, `ncr_pack/generate.py` read as text). Over weeks 47 to 50: cracks 168 (55%), burrs 60, dimension 46, scratches 32; "3 defects make 90% of rejected parts". Rising: week 47 not judged, week 48 none, week 49 burrs, week 50 none. `analytics/pareto.py` holds the pure rules; 16 unit tests pass against the key and hand-made cases (no code, busy week, noise, new defect, falling, one earlier week).
**Corrected in the plan:** it listed week 47 as rising; the approved rule can't judge the first full week of data. Rule kept, example fixed.
**Found for task 4:** the local demo database holds week 47 twice, the second from a re-export where 29 parts went from pass to fail; counting rows would show 328 cracks instead of 164. The service's test loads the planted file twice and a disagreeing copy.
**Next:** task 3, the Figma screens, which need Swatantra's own approval.

## D-024 · Defect Pareto built (22 Dec 2026)
- **Screens approved by Swatantra; service, API and screens built.** `GET /pareto`, `/pareto/{code}`, `/pareto/download.csv`; tile "Defect Pareto" for everyone who may view 8D investigations. *Why:* a Pareto is where an investigation starts, so it follows 8D's view rights (admins see none).
- **One result per part, station, check and time; the newest load wins; a part counts once per defect.** *Why:* plants re-export files; counting rows would double rejects.
- **Rejected parts open Traceability Q&A's part history,** only for people who may ask it. *Why:* the next question is what the part went through, and that page already answers it.
- **"Show all" returns up to 1,000 parts.** *Why:* one page should stay fast; more is a download.

## D-024 Rlabs Studio: an AI layer over existing MES tools, proven on a fake MES, with its own brand — 2026-12-22
**Decided by Swatantra:**
- "We don't have to replace anything; we build products over the existing tools."
- Fake MES data that behaves as a company's MES comes first, and the platform is built over it.
- Studio goes under **MES Intelligence → Rlabs Studio**.
- Studio gets its own design environment (colours, logo, brand identity). If no direction fits, it continues with today's look.

**Written (Architects + MES teams):** `docs/products/rlabs-studio.md`.
- Six parts: Explain, Verify (7 code checks + replay), Change (incl. bulk), Floor helper, Shortcuts (prepare, one confirm), Closed loop from 8D.
- Demo MES: a separate small service, reached only through a vendor-neutral `MesAdapter`.
- Slices S0 to S6.

**Designed (Designers + MES teams):** `design-squad/rlabs-studio/brief.md`, with Figma file Rh1QdKX2oHnnPDNwBLaf1N.
- Analysis of today's screens.
- Three directions, contrast computed: A Viridian Workbench, B Fuchsia Forge, C Cobalt Studio (today's look).

*Why over, not replace:* plants won't rip out a validated MES; prepare-then-commit keeps the MES's own checks; it matches D-008.
*Why a fake MES:* no client and no licensed system can be used. Our own ISA-95-based format, not shaped like any vendor's product, gives answer keys for every part.
*Input used:* Swatantra's earlier spec, for its vendor-neutral ideas only ("AI compiles, determinism runs", typed graph, seven checks, dry run, pilot KPIs). Its replacement strategy and vendor internals are left out (employer boundary).
**Unchanged:** D-008's start conditions (contract and licence check first), the approval rule, and D-020's order. Only documents and Figma were made; no code.
*Disagreements, left visible:*
- Vikram: Demo MES must stay tiny.
- Sanjay: Shortcuts first after S0; Rohan and Ingrid: Explain first.
- Maya and Leo: direction A; Zara: B; Ingrid: A or C.
**Waiting on Swatantra:** pick a brand direction; approve the product document; choose when S0 may start.

## D-025 Studio brand: Direction A, Inter + Funnel Display, logo redesign in progress — 2026-12-22
**Decided by Swatantra:** Direction A (Viridian Workbench) colours; Inter and Funnel Display only; the first logo is rejected. Six new logo concepts are in the Figma file (board "Logo concepts v2"), waiting for his pick. Public research on Process Builder and Desktop Client comes next, to sharpen Studio's design (`design-squad/rlabs-studio/decisions.md`).
**Later the same day:** logo round 3 follows the Ruveqalabs logo's style (four options, Fan out recommended), waiting for Swatantra's pick. The research on existing tools is done (`design-squad/rlabs-studio/research-existing-tools.md`), and its design changes are in the product document.

## D-026 Studio logo chosen; map of where AI takes over the work, for approval — 2026-12-22
**Decided by Swatantra:** the Fan out logo.
**Proposed (MES, Architects, Designers):** `design-squad/rlabs-studio/ai-transformation-map.md`. One app with two rooms (Build for engineers, Work for operators). Lead with understanding, changing and **proving** existing MES logic, because "chat with your MES" is already sold by others. Compare (old version against new) is added to the first slice.
*Why Compare:* a partner of the vendor says the 2025 Apriso release needs manual migration and re-validation of existing processes, so plants have a reason to need it.
*Biggest unknown:* whether a plant can export its process logic, and whether its licence allows a third party to read it.
**Unchanged:** D-008 conditions, no code.
**Waiting on Swatantra:** approve the app's shape and the order.

## D-027 Studio phase 1: covers building and changing, connects by MCP or similar, two senior approvals — 2026-12-22
**Decided by Swatantra:** phase 1 covers what a process authoring tool is for; fake MES data may be created for testing; Studio connects through MCP or another connector and completes the work; a senior authority approves before pre-prod and before production.
**Designed (Architects + Designers):** `docs/plans/rlabs-studio-phase-1.md`, 26 Figma screens, and `database/seeds/demo_mes` (11 of 11 checks pass).
**How approval is enforced:** by the connector, with a signed approval for one package and one environment; never by the AI, never by the author. *Why the connector:* a rule that lives only on a screen can be bypassed.
**Changes D-024:** the change no longer ends as a package to import by hand, where the plant's tool allows imports. **Extends D-008:** approval now also before pre-prod.
**Unchanged:** D-008 condition 1 (contract and licence check) before app code; fake data only; MFA (D-013) before any real approval.
**Not covered yet:** background jobs, links to other systems, many plants, languages, the code editor screen.
**Waiting on Swatantra:** the screens; who approves at each gate; starting the contract check.

## D-028 Studio development plan in seven phases, approved — 2026-12-22
**Approved by Swatantra the same day ("Approve the plan").** Phase 0 started: tasks 0.5 and 0.6. App code still waits for 0.1.
**Done the same day:** four more screens (30 in all, each in light and dark) and ADR-020 to ADR-023, proposed. ADR-019 stays reserved for Supplier quality. *New condition from ADR-022:* before a real plant, approvers sign with their own passkey, so not even our server can fake an approval.
**Asked by Swatantra:** a phase-wise development plan. **Written (Architects):** `docs/plans/rlabs-studio-development-plan.md`.
**Proposed order:** 0 Ready · 1 Understand · 2 Change · 3 Release (Demo MES) · 4 Work · 5 Pilot · 6 Grow. What D-027 calls phase 1 is development phases 1 to 3.
*Why:* reading is the lowest risk and useful alone; checks come before AI drafts; nothing is written to an MES until approvals work.
*Found in the code:* background workers and `identity/signatures.py` are empty files, so both are in the plan.
*Disagreements, left visible:* Kiran would show phase 1 to plants before phase 2; Nikhil wants AI drafting before hand editing; Elena wants MFA before phase 3.
**Waiting on Swatantra:** contract and licence check, the screens, who approves at each gate, and the order against D-020.

## D-029 Studio development started; Studio is for IT only; live MES data is the target — 2026-12-22
**Decided by Swatantra:** start building Rlabs Studio under the new MES Intelligence section. It is only for IT people who work on process authoring and client tools. Once connected to a plant's MES it works on live data.
**Effect on D-008:** app code began before the contract and licence check (condition 1), on fake data only. The check is still open, and still comes before any real vendor system, client file or sale.
**Effect on the plan:** new role "MES engineer"; every other role is refused. The operator parts of phase 4 leave Studio.
**Built (slices 1.1 to 1.3):** `backend/app/modules/studio`, migration 0022, `/mes` and `/studio` screens, `design-system/rlabs-studio`. Finds exactly the 3 planted problems. No AI yet: every sentence is written by code.
**Waiting on Swatantra:** the contract check; who approves at each gate; the order against D-020.

## D-030 SQL Server workspace in Rlabs Studio, for later — 2026-12-22
**Decided by Swatantra:** Studio also gets a tool for SQL Server work (run queries and the usual tasks), but not now. It is in phase 6 of the development plan.
**To settle at design time:** senior approval for data changes in pre-prod and production, limits, audit, and each vendor's licence terms. ADR-021 stays as it is.

## D-031 MES and Quality Intelligence: separate screens in one application — 2026-12-23
**Decided by Swatantra:** both sections stay separate in UI and UX under one application. Their data may connect underneath if required. Links between screens and the UX were to be checked and fixed in both.
**Done:** every reachable screen opened as five roles (191 pages). No link or breadcrumb leads from one section into the other, and none leads to a dead end.
**Fixed:** a refused right looked like a broken connection; unknown addresses showed a bare 404; eight addresses showed an empty page; plant data sat under NCRs; the drift title counted drifts that are over; supervisors had no link to their sorting tasks; Studio's breadcrumbs differed from page to page.
**Also built:** Compare in Rlabs Studio (slice 1.5).
