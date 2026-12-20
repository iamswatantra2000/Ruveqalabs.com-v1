# SPC drift warnings, first version: plan

20 Dec 2026 · **Status: waiting for Swatantra's approval. Nothing is built.**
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
3. It learns what is normal from that station's own steady running, and starts again after a tool change.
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

**Code:** a new module, `drift`, reads measurements through `mesdata`'s `service`, and emails go through `notifications`. The check runs in the background import job, so loading a file doesn't wait for it. New tables for warnings and emails have `tenant_id` and forced RLS. `process_parameters` needs an index by station and time. The method gets its own decision record (ADR-018).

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
