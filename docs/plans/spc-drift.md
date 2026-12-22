# SPC drift warnings, first version: plan

20 Dec 2026 · **Status (21 Dec): built on `feat/any-plant`, walked through by Kavya, not live.** Commits `8f24659`, `9c3d1da`, `436a894`; ADR-018; docs page `spc-drift-early-warning.mdx`. Going live waits for the joint go-live with Swatantra.
Owners: Kiran (scope), Rohan (plant data), Ingrid (drift rules), Vikram (design), Elena (safety). Third application in Quality Intelligence.

## Goal

Tell the quality engineer that a measurement is going wrong **while the parts are still good**, in the app and by email.

**Example, on the demo plant:** ST20 press force has limits of 160 to 195 kN and normally runs at about 181. We added a creep of 2 kN a day. The rules noticed it after 9 to 12 hours. The first part outside the limit came after 57 hours.

## Done when

1. Every drift planted in the answer key is found, and found before the first part outside the limit when the drift is slow.
2. On the weeks with nothing planted, there is at most **one** warning a week per measurement.
3. Each warning says the station, the measurement, since when, how far from the limit, and what changed around then (tool, material, setting).
4. A warning opens the list of parts to check, and can start an NCR that the engineer fills in.
5. One upload sends at most one email to each person, and loading the same file again sends none.
6. Nobody sees or is emailed about another company's or plant's data.
7. Kavya completes a walkthrough in the browser without help.

## What it covers

| Covered | Not covered |
|---|---|
| Slow creep, such as a tool wearing out | Pass or fail checks ("crack: yes/no"): drift needs numbers |
| Sudden jumps, such as after a die change, caught just after they start | The root cause: that is the 8D's job |
| Any measurement in the loaded file: force, torque, size | Changing a machine or a limit: we only read |
| Measurements with limits. Without limits it can still warn, but can't say how close the limit is | Live machine data: later |

## How it works

1. Someone loads a plant file, as today.
2. After loading, **our code** checks each measurement at each station. No AI.
3. It learns what is normal from that station's own steady running. After a tool change, the first parts are compared with the **old** normal, so a jump is still caught. Then it learns the new normal.
4. If the values leave normal, it saves one warning. The same drift in the next file updates that warning; it doesn't make a new one.
5. The app shows the warning, and the email goes out.
6. The engineer marks it **Checked** with a short reason, or raises an NCR.

**The rules.** Average every 25 parts, then use two standard tests: one point far outside normal (a jump), and a weighted average that notices small, steady shifts (a creep, called EWMA). Both are published methods.
**What we tried on the demo data:** these two gave 0 to 5 alarms per measurement over 5 to 21 days, some of them real changes. A third common rule, "8 in a row on one side", gave 2 to 5 and fired most on the quiet week, so it is left out. The final settings come from task 1, not from this quick try.

## Email

| | |
|---|---|
| **When** | Right after a file is loaded, only if there is a new warning |
| **Who** | Quality engineers of that plant who have an email address. Each can switch it off |
| **How many** | One email per upload, with all its new warnings |
| **What it says** | Station, measurement, since when, and a button that opens the app |
| **What it leaves out** | Part numbers, customer names and operators, because an email leaves our access control (Elena) |
| **If sending fails** | The warning is still in the app. The failed email is tried again |

Example:
> **Press force at ST20 is creeping up**
> Plant 1, Line 3. Since 9 December, 14:00. All parts are still within the limit.
> [Open the warning]

**Already built:** sending email, and an "emailed once" record for late 8D actions. **New:** a record for drift emails, and the on/off switch.

**Needed from Swatantra before real emails go out** (not needed to build or test):
1. A mail account to send from. Free ones exist; we pick one together.
2. The sender address, for example alerts@ruveqalabs.com.
3. A few DNS records at Hostinger, so the emails don't land in spam.

Until then, emails are written to a log, so we can test everything.

## Build order

One task at a time. Each ends with passing tests.

| # | Task | Owner | Done when |
|---|---|---|---|
| 1 | **Answer key:** fake weeks with a slow creep, a jump, and nothing at all. Then set the rules on them | Tanvi, Ingrid | "Done when" 1 and 2 pass in a small script |
| 2 | **Screens:** the list, one warning with its chart, the email, and the empty, loading and error states | Maya, Leo | Swatantra approves them |
| 3 | **Find and show:** the check after loading, saved warnings, the list and the chart | Aman, Sara, Naina | Every planted drift shows in the browser |
| 4 | **Email** | Aman, Ravi | Right people, one email, no repeats, none for another plant |
| 5 | **Act:** Checked with a reason, parts to check, start an NCR | Aman, Naina | An NCR opens with the parts filled in, for the engineer to confirm |
| 6 | **Walkthrough** | Kavya, Ravi | Passes without help; Swatantra decides about going live |

## Architecture

```mermaid
flowchart TD
  F[Plant file] --> I[ingestion: check and load]
  I --> M[(mesdata: values, limits, tool changes)]
  I -- "check needed, saved with the load" --> D[drift: the check, NEW]
  M --> D
  D --> W[(drift: warnings, NEW)]
  W --> S[Drift screens, NEW]
  W --> N[notifications: drift email, NEW]
  N --> S
  S --> C[ncr: new NCR, filled in]
```

**Which part does what**

| Part | Job | Today |
|---|---|---|
| `ingestion` | Loads the file. New: notes "this plant needs a check" in the same save, so a check can't be lost | Built, small change |
| `mesdata` | Gives the measurements in time order, newest import per part, through its `service`. Also tool and plant changes | Built, one new read |
| `drift` | Runs the two rules, saves the warnings, serves the screens | New |
| `notifications` | Sends the email once and remembers it | Built for 8D actions, one new kind |
| `ncr` | Opens the New NCR form with the parts filled in | Built, small change |

**Running in the background.** There is no background worker today (`workers/imports.py` is an empty file), so this is new work. First version: the API answers the upload, then runs the check in the same program. If the program restarts in between, the saved "check needed" is picked up when the plant's next file loads or someone opens the drift page. A separate worker program waits until checks become slow. *Why:* one less program to run while the backend is on one computer.

**New tables** (each with `tenant_id`, forced RLS and a policy)

| Table | Holds |
|---|---|
| `drift_checks` | Plant, import, waiting / done / failed, how new the data was |
| `drift_warnings` | Station, measurement, jump or creep, since when, normal, now, limit, what changed, open / checked, who and why |
| `drift_emails` | Warning, person, sent or failed. One row per pair, which stops repeats |
| `drift_email_off` | People who switched the email off |

Plus one index on `process_parameters`: plant, line, station, measurement, time.

**API**

| Call | Does |
|---|---|
| `GET /drift` | Warnings in the person's plants, and how new the data is |
| `GET /drift/{id}` | One warning with its chart points (averages, not every part) |
| `GET /drift/{id}/parts` | The parts to check |
| `POST /drift/{id}/checked` | Marks it checked, with a reason |
| `PUT /drift/email` | Email on or off |

**Who can do what.** The role map already has "act on SPC". Quality engineers, quality heads and process engineers can act; supervisors, plant heads and auditors can only look. Nothing to change there.

**Cases the code must handle**

| Case | What happens |
|---|---|
| The import is rolled back | The check runs again. Warnings that rested only on that data close as "data removed" |
| An older file is loaded later | Values are ordered by when the part was measured, not by upload |
| The same parts are loaded twice | Only the newest import counts |
| Too few parts to know normal | It says "still learning" and gives no warning |
| Missing limits | It still warns, without "how close to the limit" |
| Limits changed between files | It uses the limits on the newest rows |

## Build details

| # | Where | Tests that must pass |
|---|---|---|
| 1 | `database/seeds/` for the fake weeks, `modules/drift/rules.py` (pure calculation, no database) | Planted creep, jump and quiet weeks; a die change; blank limits; too few parts |
| 2 | `design-squad/spc-drift/`: warnings list, one warning, email, every state | Swatantra's approval |
| 3a | Migration 0020, `modules/drift/` service and repository, the new `mesdata` read, the call after loading | RLS test, rollback, same file twice, older file later, restart in the middle |
| 3b | `frontend/src/features/drift/`, the tile in `portal/catalog.ts`, the count on the Quality page | `make web-check`, then seen in the browser in light and dark |
| 4 | `notifications` and the email text. `SMTP_URL=log` until the mail account exists | One email per upload, none when switched off, none for another plant, a failed one tried again at the next check |
| 5 | Checked with a reason, parts to check, New NCR filled in (500 parts at most) | Audit entries, no right to act means no button and a refusal from the API |
| 6 | Kavya's walkthrough, docs page `spc-drift-early-warning.mdx`, ADR-018 | "Done when" 1 to 7 |

Task 3 is the biggest, so it is split in two.

## Not in this version

| Not now | When |
|---|---|
| Daily summary email, WhatsApp, SMS | If engineers ask |
| Warnings within minutes | With live machine data |
| Cp and Cpk reports | Next step after this version |
| Asking the Quality agent "what is drifting?" | Next step after this version |

## Risks

| Risk | What we do |
|---|---|
| **False alarms.** People stop reading the emails | Two strict rules, and the limit in "Done when" 2 |
| **Late warnings.** It is only as early as the last upload | Say on the screen how new the data is. Never call it live |
| A plant's file has no measurements | Say so plainly, and name the column that is missing |
| A station was already bad when we learned "normal" | Show the normal range next to the limits, so the engineer can see it |
| Elena's 22 January security check slips | It must still pass before any real plant data, and email adds one more thing to check |

## What Swatantra approves

1. The scope: creep and jumps in measurements, found by statistics, not AI.
2. Email in the first version, to quality engineers, right after an upload.
3. Starting task 1. The screens come back for a separate approval.
