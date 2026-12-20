# 8D for any plant: final plan

17 Dec 2026 · **Status: approved by Swatantra on 17 Dec 2026. Step 1 built on 17 Dec; step 2 (ADR-014) approved the same day; step 3 (screens approved) built the same day; step 4 built the same day (4a time zone and 4b the other settings with their screens, both live); step 5 (screens approved) built the same day, live since 18 Dec; steps 6, 7 and 8 built on 18 Dec, live since 19 Dec after the screen review. Three fake plants each close an 8D.**
Teams: Architects (Vikram, Kiran, Elena), Developers (Aman, Sara, Naina, Ravi), MES (Rohan, Sanjay, Priya, Tanvi, Ingrid, Kavya).
Once approved, this sets the order of work after the 8D v1 flow in `8d-capa-v1.md`.

## Goal

A guided 8D that any discrete-parts plant can use with **setup, not new code**, and that gets smarter as the plant adds data.

| Level | The plant gives us | The app does |
|---|---|---|
| 1. No data | typed lots, dates, quantities | guides containment, "what changed?", 5-Why, actions and the report |
| 2. Some data | any Excel or CSV | finds suspect parts and says what is missing |
| 3. Full trace | parts, machines, tools, lots, checks | ranks likely causes with evidence |

**The whole plan is done when** three fake plants (empty, lot-only, full data) each take a complaint to a closed 8D with no code change.

## What we build, in this order

One step at a time. Each step ends with passing tests, a walk through the app by Kavya, and a demo to Swatantra.

| # | Step | Owner | Done when |
|---|---|---|---|
| 1 | **Fix wrong answers** | Aman, Ravi | The five checks in "Step 1 in detail" pass |
| 2 | **Design parts, lots and machines** (paper only) | Vikram, Priya, Sara | Swatantra approves an ADR with the table changes |
| 3 | **8D with no plant data** | Aman, Ravi | An empty plant takes a complaint to a closed 8D; typed facts are marked "entered by hand" in the app and the report |
| 4 | **Plant settings** | Sara, Naina | Time zone, defect codes, limits, serial format, staff ID format and what each location name means are set on screen for a new plant |
| 5 | **Match your columns** (Excel and CSV, any measurement) | Aman, Ravi | An unseen file loads after matching; the next file of that shape needs no matching |
| 6 | **Better tracing** | Priya, Aman | A lot-only plant gets the right suspect quantity; two machines at one station are separated; "12 of 14 parts share this" is shown with the 2 that don't |
| 7 | **Customer-ready 8D** | Ravi, Kiran | Photos, an editable 5-Why and one customer Word template go out with no retyping |
| 8 | **Deadlines and reminders** | Aman, Naina | Customer due date, late list and email reminders work for a late action |

Alongside: **Tanvi** builds the fake plants and their answer keys, one step ahead of the step that needs them. The answer keys become AI test cases.

## What we do not build now

| Not now | Why | Look at it again when |
|---|---|---|
| Live MES, machine or ERP connections | Files are enough to start, and every plant's system differs | a client asks after using files |
| Writing into a client's MES | Too risky; we stay read-only | not in v1 |
| Food, pharma, chemical batch rules | Different processes and regulations | discrete parts work well |
| Ask the MES, more dashboards, camera AI | They don't help finish an 8D | step 8 is done |
| More AI-written sections | People write D5 to D8 (D-003) | the AI test set passes |
| Cause ranking on too little data | A confident wrong cause is worse than none | never; the app says what is missing |
| Recheck after 30/60/90 days, memory of past 8Ds | Valuable, but they need closed 8Ds first | straight after step 8 |
| More languages | Needs real users to choose which | a client asks |

## Step 1 in detail

Branch `feat/any-plant`. No new screens; one question is added to the import report.

| Task | Change | Files | Check |
|---|---|---|---|
| 1.1 | The escape cause names the real defect, not "cracked" | `investigation/causes.py` | unit test: a burr says burr; BRK-220 still ranks the same top 3 |
| 1.2 | With no recorded tool change at a station, don't suggest a tool range from it; offer lots or a range set by hand | `mesdata/trace.py`, `investigation/service.py` | integration test: a plant without tool changes never gets its whole line suggested |
| 1.3 | One number format per file. `1,234` is never guessed: if the file doesn't prove the format, ask | `ingestion/validate.py` | unit test: US, German and Indian text numbers give the same values |
| 1.4 | One date order per file. If the file doesn't prove it, ask; if it contradicts itself, the unclear rows are errors | `ingestion/validate.py` | unit test: `05/11/2026` follows the file's order and never loads unanswered |
| 1.5 | The question and answer: save it on the import, check the file again, record it in the audit trail | migration on `import_jobs`, `ingestion/service.py`, `ingestion/api.py`, `features/imports/job-view.tsx`, `features/ncr/raise/inline-import.tsx` | integration test and browser check, from both the Imports page and Raise NCR |

**Expected side effect:** One of Tanvi's expected results changed (the unclear date in `b02_dates.xlsx` is now an error), because the old rule only warned. It was changed by hand and the generator reproduces it.
**Still must hold:** the BRK-220 answer key (1,246 suspect parts, same top 3 causes), the tenant isolation tests, `make lint` and `make web-check`.

## Rules for every step

- Every new tenant table gets `tenant_id`, forced RLS and a policy.
- Numbers come from code. AI only writes words, and every sentence cites a record.
- The app always shows how much data an answer is based on.
- Mixed returns (Ingrid's rule): show the parts that don't match, and the engineer decides.
- Fake data only.

## Before any real client data (Elena's gate)

Hosting in the client's region · daily backups with a tested restore · error alerts · an admin can replace a lost Employee ID on screen · office roles need a second check at sign-in (MFA) · filled-in runbooks · the AI test set passing. This can run alongside steps 5 to 8, but no real file is uploaded before it is finished.

## Risks

| Risk | What we do |
|---|---|
| Fake plants are cleaner than real ones | Swatantra talks to 5 quality engineers while we build; their answers can reorder steps 6 to 8 |
| Lots change the core tables | Design in step 2, before steps 3 to 6 depend on them |
| Level 1 feels like a Word form | Step 5 can't slip: finding causes from data is why clients pay |
| The 6 January target was written for the demo plant | Replaced by the two dates below |

## Dates (approved by Swatantra on 17 Dec, replace 6 January)

| Date | What is true |
|---|---|
| **Fri 8 Jan 2027** | Steps 4 to 8 done: three fake plants each take a complaint to a closed 8D |
| **Fri 22 Jan 2027** | Elena's gate passed: the first real client file can be uploaded |

Building isn't the slow part: steps 1 to 3 took a day. The dates allow for screen and design approvals,
the 5 quality engineer interviews, and time to fix what they find. If interviews slip, the dates slip.

## What Swatantra approves

1. The order of the 8 steps.
2. The "do not build now" list.
3. The start of step 1. Step 2's table design comes back as a separate approval.
