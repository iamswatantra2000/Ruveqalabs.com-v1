# 8D / CAPA Copilot v1 — development plan

7 Dec 2026 · scope = council decision D-001 "pilot cut" (`council/decisions.md`) · method = Build Method (done first, thinnest slice, WIP = 1, Decisions + Learnings per task).
Sources: spec tab 13 (slices 0–6), sub-app 1 blueprint (https://claude.ai/artifact/Toh3GLGmsbggwv4hsho2L3), design-squad flows (`design-squad/ruveqalabs-8d-copilot/flows.md`).

> **17 Dec 2026:** the 6 January date is replaced by 8 and 22 January; see `8d-any-plant.md`.

## Done (Gate 4, was Wed 6 Jan 2027)
On one AWS Mumbai environment, signed in as a QE on the BRK-220 demo plant, in under 15 minutes:
1. Upload the demo MES workbook → mapped, validated, loaded (a broken file gets a clear report).
2. Raise NCR for CC-2026-118 (14 cracked BRK-220 brackets) → suspect range matches the example 8D → confirm and block → floor containment tasks ticked on the tablet.
3. Find cause: press force, die T-42 and OP29 rank top 3; ML-8815 is **not** ranked as a cause.
4. Draft 8D: D2–D5 drafted by AI, every sentence with a valid citation; D1, D6–D8 written by people.
5. Quality head approves (author can't); CAPA tasks with owners and due dates; quality head closes.
6. Export the 8D in the customer's template (Word / PDF). Full audit trail visible.
Plus: forced-RLS suite green, eval set (30 cases) green with root cause in top 3 on ≥ 8 of 10 replays, capstone e2e green in CI.

## What changed from spec tab 13 (D-001)
| Area | Spec tab 13 | v1 now |
|---|---|---|
| Environments | staging + prod via Terraform | one AWS Mumbai env (managed Postgres + containers), runbook instead of Terraform |
| AI orchestration | LangGraph | plain Python pipeline behind `ai_gateway` |
| AI traces | Langfuse | `llm_calls` table in Postgres, read by the eval runner |
| Past cases | similar past 8Ds via pgvector | cut; services import for pilots later |
| CAPA | verify loop D6–D8 | task list → quality head closes |
| Output | 8D PDF (S17) | export to the customer's 8D template (Word + PDF) |
| Ask the MES | slice 6 | slice 6, last; may slip past Gate 4 without blocking it |

Unchanged: modular monolith rules, forced RLS on every tenant table, insert-only audit, numbers from code / words from AI, citation check, no self-approval, floor tablet for containment only, Signal semantic tokens only.

## Slices
| Slice | Dates | Backend / data | Frontend (Signal) | AI | Done when |
|---|---|---|---|---|---|
| **0 · Skeleton (finish)** | 7–13 Dec | T0.11 CI (lint, types, unit, integration, RLS suite); T0.12 single Mumbai env; ADR-004/009/010/011 rewritten per D-001 | T0.10 sign-in + NCR list empty state | — | QE signs in on the Mumbai env, creates an empty NCR; a second tenant can't see it |
| **1 · Data import** | 14–17 Dec | import jobs, signed upload to S3, staging tables, `COPY`, validation SQL, load, rollback by `import_job_id`, mapping templates | import wizard (upload → detect → map → validate → confirm), data-health card | — | demo workbook loads with correct counts; broken fixture gets a row-level report; rollback works |
| **2 · Trace + contain** | 18–21 Dec | trace queries, suspect range, NCR state machine draft → investigating → contained, containment tasks | New NCR (inline unknown-serial block), NCR workspace step 1 Contain, floor mode task list | — | suspect range for CC-2026-118 matches the example 8D; floor ticks show live |
| **3 · Find cause** | 22–25 Dec | good-vs-bad factor ranking, change/event timeline, findings table (stored once per NCR) | workspace step 2 Find cause: progress card, factors, changes, evidence drawer | — | press force, die T-42, OP29 top 3; ML-8815 not a cause (known-answer tests) |
| **4 · Cited 8D draft** | 26–30 Dec | draft job, citation check, `llm_calls` trace, per-tenant cost limit, employee-ID pseudonymisation | workspace step 3 Write 8D: AI-draft badges, citation chips, Accept / Edit / Delete, gaps list, AI-unavailable banner | gateway pipeline (classify small, draft strong), JSON schema, India-region provider with no retention | every shown sentence has a valid citation; eval score recorded in CI |
| **5 · Approve, act, export** | 31 Dec–2 Jan | review / return transitions, CAPA tasks + reminders, close, export job (Word + PDF from the customer template) | step 4 Approve (return needs a comment), step 5 Act and close, history panel | — | Draft → Closed with audit rows; author can't approve; export opens in Word |
| **6 · Ask the MES (basic)** | 3 Jan | 6 semantic views, text-to-SQL with validator | ⌘K bar, answer + record table | ask pipeline | "Where did ML-8815 go?" answers with the right serials; SQL-safety tests green |
| **Harden → Gate 4** | 4–6 Jan | capstone e2e, backups + restore test, MFA for office roles, deletion/export path | polish, empty/error states | evals green | Done list above passes; retro written |

Gate 3 (all slices merged) is 3 Jan; Gate 4 (release candidate v0.9) is 6 Jan. If a slice runs late, Ask the MES moves past Gate 4 first, then the PFMEA document lookup inside slice 4.

## Design hand-off (Figma design squad, 8–13 Dec)
Screens are needed one slice ahead of the build, in this order:
1. Import wizard + data-health card (needed 14 Dec)
2. New NCR + NCR workspace step 1 Contain + floor task list (18 Dec)
3. Workspace step 2 Find cause + evidence drawer (22 Dec)
4. Workspace step 3 Write 8D with citations (26 Dec)
5. Step 4 Approve, step 5 Act and close, export preview, history panel (31 Dec)
6. Home (role "needs me"), NCR list, ⌘K Ask the MES (3 Jan)
Remove from the existing Figma screens: the past-cases panel and the D6–D8 verify columns. Add: export to customer template.

## Pilot readiness (after Gate 4, before the first pilot — Elena's "Now" list)
Trust page and pre-filled questionnaire · lawyer-reviewed pilot agreement + DPA · contracting entity · mapping-template library for the pilot's export.

## Risks
| Risk | Guard |
|---|---|
| ~18 h/week on top of a day job vs 30 days | WIP = 1; cut order above; council meets if a gate slips |
| Demo data cleaner than real exports | ask for one anonymised export in discovery calls before pilots |
| AI draft quality | findings by code first; citation check; evals block releases |
| One RLS mistake leaks data | RLS suite on every push (T0.11) |
