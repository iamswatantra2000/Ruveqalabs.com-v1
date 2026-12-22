# Rlabs Studio: development plan

22 Dec 2026 · Architects: Vikram (chair), Kiran, Elena, Nikhil · **Status: approved by Swatantra on 22 Dec 2026. He started development the same evening, on fake data, ahead of task 0.1 (D-029). Slices 1.1, 1.2, 1.3 and 1.5 are built; 1.4 (AI explanations) is left in phase 1.**

| Read with | For |
|---|---|
| [Product document](../products/rlabs-studio.md) | what Studio is and why |
| [Phase 1 design](rlabs-studio-phase-1.md) and [Figma](https://www.figma.com/design/Rh1QdKX2oHnnPDNwBLaf1N?node-id=11-3) | the 26 screens, the connector and the approval rules |
| [Fake MES data](../../database/seeds/demo_mes/README.md) | what we test against |

**On names:** the design work called everything up to "live in production" phase 1. That is too much to build in one go, so this plan splits it into **development phases 1, 2 and 3**.

---

## 0. Two rules added on 22 Dec 2026 (they win over the rest of this plan)

1. **Studio is only for IT:** the people who work on process authoring and client tools. The system has a role for them, **MES engineer**, which opens Studio and nothing else. Senior approvers come in only to approve (phase 3).
   *So phase 4's operator parts (4.2 "Why did it stop?" and 4.3 "Do it for me") are out of Studio.* 4.1 stays: a closed 8D sends a change request to IT.
2. **Live is the target.** Files are only the start. Once connected, Studio reads processes and part data from the plant's MES as they are now, and approved changes go back the same way:

| | Now | Phase 3 (Demo MES) | Phase 5 (a real plant) |
|---|---|---|---|
| Processes | a file someone loads | read through the connector; a change made in the MES shows up by itself | the same, from the plant's test system first |
| Part data | none | live parts, for replay and for watching a new version | the same, read only |
| Changes | none | go in after approval | the same |

**Not known yet:** whether a given MES offers this from outside, how fresh its data is, and what its licence allows. A connector says what it can do, and Studio shows only that, with the time of the last reading on screen.

---

## 1. The plan on one page

| Phase | Name | What a person can do at the end | Touches the MES? | Size |
|---|---|---|---|---|
| **0** | Ready to start | Nothing new. Checks and decisions are done | No | your decisions |
| **1** | Understand | Load a process, read it in plain words, compare two versions | Reads a file | M |
| **2** | Change | Ask for a change, edit it, and prove it is safe | No | L |
| **3** | Release | Put it in test, pre-prod and production, with two senior approvals, and go back | **Yes**, Demo MES only | L |
| **4** | Work | Turn a closed 8D into a check. Give operators help and one-confirm shortcuts | Yes, Demo MES only | L |
| **5** | Pilot | One real plant uses phases 1 to 3 | **Yes**, the client's test system first | depends on the client |
| **6** | Grow | More plants, background jobs, ERP links, languages | Yes | not sized |

```mermaid
flowchart LR
  P0[0 Ready] --> P1[1 Understand] --> P2[2 Change] --> P3[3 Release] --> P4[4 Work]
  P3 --> P5[5 Pilot] --> P6[6 Grow]
  G1{{Contract and<br/>licence check}} -.-> P1
  G2{{MFA, hosting,<br/>Elena's gate}} -.-> P5
  G3{{A plant asks}} -.-> P5
```

**Why this order**
- Reading is the lowest risk and is useful alone, so it goes first.
- An AI draft is only safe once code can prove it, so the checks come before the drafting inside phase 2.
- Nothing is written to any MES until the approvals work.

**You can stop after any phase** and still have something that works and can be shown.

---

## 2. Rules for every phase

1. **AI drafts, code checks, a senior person approves.** AI never approves, and has no key to pre-prod or production.
2. **Build over the plant's tools; replace nothing.** Studio never runs a station or writes to a machine.
3. **Fake data only** until phase 5. Public standards only; nothing from Swatantra's employer or its clients.
4. **One slice at a time** (WIP = 1). Answer key first, then code, then screens.
5. **Module rules of this repo:** other modules only through their `service`; every new tenant table has `tenant_id`, forced RLS and a policy; tenant data only inside `tenant_transaction(...)`.
6. **Design:** Figma first and approved. Studio's teal, Inter and Funnel Display, Ruveqalabs' button shapes, light and dark.

**A slice is done when:** its answer key passes, another company can't see the data (RLS test), `make test` passes, the screens match Figma in light and dark, empty, loading and error states work, Kavya completes it without help, and decisions and learnings are logged.

---

## 3. What we have and what is missing

| Part | Today (checked in the code, 22 Dec) | Needed for |
|---|---|---|
| Sign-in, companies, RLS, audit trail | Built | all |
| AI gateway (typed answers, every call logged) | Built | phase 1 |
| File storage | Built | phase 1 |
| Past parts and measurements (`mesdata`) | Built | phase 1 |
| Fake processes, 4,812 parts, answer key | Built, 11 of 11 checks pass | phases 1 to 3 |
| 30 screens in light and dark | Designed, waiting for approval | phases 1 to 3 |
| `studio` module and screens in code | Missing | phase 1 |
| Studio colours in code | Missing. New package `design-system/rlabs-studio/`; Signal stays untouched | phase 1 |
| Background workers | **Empty files today** | phase 1 if reading takes over 10 s, else phase 2 |
| Electronic signatures (`identity/signatures.py`) | **Empty file today** | phase 3 |
| Any MCP connector | Missing | phase 3 |
| Second sign-in check (MFA) | Not built (D-013) | phase 5 |
| Code editor screen | Designed 22 Dec (screen 24) | phase 2 |

---

## 4. Phase 0: Ready to start

**Goal:** remove what could stop or harm the work later.

| # | Task | Owner | Done when |
|---|---|---|---|
| 0.1 | Employment contract and vendor licence check (D-008, condition 1) | Swatantra, Business team, a lawyer | A written answer: may Swatantra build and sell this, and what is off limits |
| 0.2 | Approve the 30 screens | Swatantra | Yes, or a list of changes |
| 0.3 | Decide who approves at a plant | Swatantra | One person for both gates, or a different one for production |
| 0.4 | Decide the place in the queue against D-020 (quality tools, then linking them) | Swatantra | Logged in `council/decisions.md` |
| 0.5 | Design what is missing: code editor, list of approvals, "no access" page | Designers | **Drawn 22 Dec** (screens 24 to 27). Waiting for approval |
| 0.6 | Four ADRs: process graph (020), connector (021), approval (022), AI drafting (023) | Vikram, Elena, Nikhil | **Written 22 Dec**, proposed. Waiting for his yes |

0.5 and 0.6 are documents and Figma, which D-008 allows before the contract check.

---

## 5. Phase 1: Understand

**Goal:** an engineer opens a process they have never seen and understands it in minutes.
**Screens:** 1 to 10 (Home, reading, error, line overview, Explain, follow a value, Compare).

| # | Slice | Owner | Done when |
|---|---|---|---|
| 1.1 ✅ | **Read a file:** upload, check, turn it into a process graph, save the version | Priya, Sara | 5 stations and 31 steps read; `broken-stops-halfway.xml` is refused and names ST30; the same file twice makes one version |
| 1.2 ✅ | **Find problems:** the code rules | Aman, Ingrid | Exactly the 3 planted problems; nothing on ST10, ST30, ST50 or version 9 |
| 1.3 ✅ | **Show it:** Studio's own look in code, Home, line overview, process picture, follow a value | Naina, Ravi | Screens 1 to 6 match Figma |
| 1.4 | **Explain in words** | Nikhil, Aman; Aditi scores | Every sentence cites a real step, checked by code; no invented step in 31 explanations; works without AI (facts only) |
| 1.5 ✅ | **Compare two versions:** what changed, then replay past parts through both | Aman, Sara, Naina | 9 parts change with the limits; version 8 stops at part 0048411 after 217 parts; the upgraded version 7 differs in 0 parts |

**Exit gate:** Kavya explains ST40 correctly after 5 minutes with Studio, and all numbers match `answer_key.json`.
**Demo:** "This new version would have stopped your station for good on day two."
**Main risk:** real exports look nothing like ours. *What we do:* one small reader per format, one shared graph behind it.

---

## 6. Phase 2: Change

**Goal:** an engineer says what should change and gets a draft that is proven safe.
**Screens:** 11 to 17 (ask, draft, edit by hand, add a step, operator screen, new station, test result), plus the code editor.

| # | Slice | Owner | Done when |
|---|---|---|---|
| 2.1 | **Test set first:** 10 change requests on fake data, each with the right answer, plus 5 that must be refused | Tanvi, Aditi | Reviewed by Ingrid |
| 2.2 | **Prove:** all seven checks, test cases, replay with a simulated release | Aman | Each check has a file that passes and one that fails; version 9 holds twice and carries on |
| 2.3 | **Edit by hand:** change a rule, add or remove a step, reuse the plant's own blocks | Naina, Aman | Version 8 can be turned into version 9 with no AI at all |
| 2.4 | **Draft with AI**, piece by piece: values, steps, what happens on a fail, screens | Nikhil, Aman | At least 8 of 10 requests right on the first try; the other 2 caught by a check, never passed as good; all 5 refusals refused |
| 2.5 | **Operator screens and new stations** | Ravi, Maya | Weigh station drafted from one sentence; buttons at least 48 px |

**Why 2.3 comes before 2.4:** if the AI is down or wrong, the engineer can still finish the work.
**Exit gate:** "Let a supervisor release the hold" goes from sentence to a passed test, on screen, with no hand-made step.
**Main risk:** a draft that is valid but does the wrong thing. *What we do:* replay shows its effect on past parts, and a person reads the difference.

---

## 7. Phase 3: Release

**Goal:** an approved change goes live through the connector, and can come back.
**Screens:** 18 to 23 (connect, release path, two approvals, live, sent back).

| # | Slice | Owner | Done when |
|---|---|---|---|
| 3.1 | **Demo MES as a running service:** test, pre-prod and production, its own database and log | Tanvi, Priya | Runs in Docker next to the stack; Studio can reach it only through the connector |
| 3.2 | **Connector (MCP), test only** | Sanjay, Priya | A process goes in and reads back identical; anything not on the fixed list is refused |
| 3.3 | **Signed approval** | Elena, Aman | See the refusal table below: all refused, all logged |
| 3.4 | **Pre-prod, then production** at a chosen time | Aman, Ravi | Version 9 passes both gates and runs on Demo MES |
| 3.5 | **Watch and go back** | Aman, Naina | A planted wrong decision raises a warning; going back takes one press and is logged |

**What the connector must refuse (3.3):**

| Attempt | Result |
|---|---|
| Import to pre-prod or production with no approval | refused |
| An approval for pre-prod used on production | refused |
| The same approval used twice, or after it ran out | refused |
| The package changed by one character after approval | refused |
| The author approves their own change | refused |
| The AI, or text hidden inside a process file, asks for approval | refused |

**Exit gate:** Lars attacks it with the table above and gets nothing through.
**Main risk:** the plant's real tool may not accept imports. *What we do:* file exchange stays as the third way, where a person imports the approved file.

---

## 8. Phase 4: Work

**Goal:** solved problems become checks, and operators stop repeating the same screens.
**Screens:** not designed yet. Figma comes first.

| # | Slice | Owner | Done when |
|---|---|---|---|
| 4.1 | **8D to check:** a closed 8D suggests the station check that would have caught it | Aman, Ingrid | 3 closed fake 8Ds each give the expected change request |
| 4.2 | **Why did it stop?** Help beside the operator's screen, with sources | Nikhil, Ravi | 20 planted stops answered with a source; 5 that can't be answered say so |
| 4.3 | **Do it for me:** say it, check the list, confirm once | Aman, Ravi | 10 routine tasks prepared correctly; nothing is sent without a confirm |
| 4.4 | **Measure the time saved** against the classic path on Demo MES | Tanvi, Kavya | Steps and minutes for all 10 tasks, before and after |

4.1 comes first: it needs only phase 2, and it joins Studio to Quality Intelligence, which others can't copy easily.
**Exit gate:** a measured saving. Until then nobody claims one.

---

## 9. Phase 5: Pilot with one real plant

**Starts only when all of these are true:**

| Gate | Owner |
|---|---|
| Contract and licence check passed for this client and this tool | Swatantra, lawyer |
| The plant has asked for it, and gives a **test system and an export under its own licence** | Swatantra |
| MFA is live, and approvers sign with their own passkey (D-013, ADR-022) | Aman, Elena |
| Hosting region agreed and paid for (D-015) | Swatantra, Yash |
| Elena's gate passed for real client data | Elena |

| # | Step | Done when |
|---|---|---|
| 5.1 | Reader for the plant's export format | 10 of the plant's processes read; what can't be read is shown, not hidden |
| 5.2 | Explain and Compare on real processes, read only | The plant's engineer agrees with 9 of 10 explanations |
| 5.3 | Connector to the plant's **test** system | Import and read back identical |
| 5.4 | One change on **one quality station**, through both approvals | Live, watched, and the way back rehearsed |
| 5.5 | Results | Lead time, problems caught and engineer hours, compared with before |

**Never in the pilot:** a safety-related station, or a line where a stop hurts the customer.

---

## 10. Phase 6: Grow (not sized)

**SQL Server workspace** (asked for by Swatantra on 22 Dec, "we can keep it for later"): inside Studio, IT people run queries and do the everyday work they do in a SQL Server tool today, without leaving Studio.

To settle when we design it:
- Reading comes first. Changing data in pre-prod and production should need the same senior approval as a process change, with a preview of the rows it would touch.
- It is a door of its own: it needs its own rights, a limit on time and rows, and every query in the audit trail. It does **not** widen the process connector (ADR-021), which has no free query on purpose.
- The AI may write a query. A person runs it.
- Whether a plant's MES vendor allows direct work on its database is a licence question for each client.

Picked by what the pilot asks for: many plants with one standard and local differences · background jobs and ERP links · operator screens in several languages · connectors for a second MES · upgrade check as a packaged offer.

---

## 11. How it is built (Vikram)

```mermaid
flowchart TD
  UI[Studio screens<br/>frontend /studio] --> API[studio module<br/>FastAPI]
  API --> RD[Readers<br/>one per format]
  RD --> G[(Process graph<br/>and versions)]
  API --> CK[Checks and replay<br/>code only]
  CK --> MD[mesdata service<br/>past parts]
  API --> GW[ai_gateway<br/>explain, draft]
  API --> AP[Approvals<br/>signed]
  AP --> AD[MesAdapter]
  AD --> MCP[MCP server] --> DM[Demo MES<br/>separate service]
  AD --> WS[Web services] -.-> RM[Plant's MES<br/>phase 5]
  AD --> FX[File exchange] -.-> RM
```

**Code layout**

| Where | What |
|---|---|
| `backend/app/modules/studio/` | API, service, repository, models |
| `backend/app/modules/studio/readers/` | one file per format; `demo_mes.py` first |
| `backend/app/modules/studio/graph.py`, `checks.py`, `words.py` | pure parts: the graph, the checks, plain words. *Here and not in `analytics`:* only Studio uses them |
| `backend/app/modules/studio/adapters/` | `MesAdapter`, then MCP, web services, file exchange |
| `demo-mes/` | the fake MES service; imports nothing from `backend/` |
| `frontend/src/features/studio/`, `app/(studio)/` | screens |
| `design-system/rlabs-studio/` | Studio's colours, sizes and logo files |

**Data** (every table has `tenant_id`, forced RLS and a policy)

| Table | Holds | Phase |
|---|---|---|
| `studio_processes`, `studio_versions` | station, version, graph, fingerprint, where it came from | 1 |
| `studio_explanations` | AI words with their step sources. Problems are not stored: they are worked out on reading, so a better rule shows at once | 1 |
| `studio_part_sets` | past parts of a station, from a CSV until the connector brings them. A comparison is not stored: it is worked out on reading | 1 |
| `studio_changes`, `studio_test_runs` | request, draft, check results, replay | 2 |
| `studio_connections` | how to reach the MES; secrets stay in the secret store, never in this table | 3 |
| `studio_approvals`, `studio_releases` | who approved what, for where, until when; add only, never edited | 3 |

**Rights** in `core/permissions.py`: `edit_process`, held only by the MES engineer role (built). Approving pre-prod and production come in phase 3. The screens show a "Head of production engineering" as pre-prod approver; **that role doesn't exist in the system today**, so task 0.3 decides: add it, or use an existing role.

**Speed targets:** open a process under 1 s; compare on 4,812 parts under 3 s; first words of an explanation within 10 s.

---

## 12. AI plan (Nikhil)

| Job | Phase | Who does it | Passes when |
|---|---|---|---|
| Find problems, compare, replay, check | 1, 2 | **code** | matches the answer key exactly |
| Explain a step or a difference | 1 | AI on facts from code | every sentence cites a real step |
| Draft a change | 2 | AI, piece by piece, typed output | at least 8 of 10 right, 0 wrong ones passed as good |
| Help an operator | 4 | AI on SOPs and the process | every answer has a source, or says it doesn't know |

- **Model:** start with the one the gateway already uses, `claude-sonnet-5-5`, and a small model for short answers. Newer models are tried on our test set before any switch.
- **Cost:** a D4 draft cost $0.018, measured (D-019). We expect a few cents per explanation or draft; slice 1.4 measures it.
- **Without AI:** reading, problems, compare, hand edits, checks and release all still work.
- **Attacks:** process files and SOPs with hidden instructions are part of the test set from slice 1.4.

---

## 13. Size and pace

No calendar dates yet: the start depends on phase 0. Sizes are based on how long past apps in this repo took, from the commit times:

| Past work | From plan to working screens |
|---|---|
| Process capability | about 1 hour (22 Dec, 16:22 to 17:18) |
| Defect Pareto | about 1.5 hours (22 Dec, 18:13 to 19:47) |
| Drift warnings, with email and NCR link | about 11 hours on the clock, overnight included (20 to 21 Dec) |

| Phase | Slices | Compared with past work | Estimate of build time |
|---|---|---|---|
| 1 | 5 | five slices, each about a Pareto, with a new look and new tables | 1 to 2 days |
| 2 | 5 | larger than Drift; the AI test set takes several rounds | 2 to 4 days |
| 3 | 5 | a new service, a new protocol, security tests | 2 to 4 days |
| 4 | 4 | similar to phase 2, plus Figma | 2 to 3 days |

**These are estimates of AI build time, not promises.** Studio is harder than the apps above, and nothing like phase 3 has been built here before. Your reviews and approvals come on top, and have usually been what sets the pace. After phase 1 we replace these numbers with measured ones.

---

## 14. Who does what

| Team | Phases 0 to 4 |
|---|---|
| Architects | Kiran keeps scope. Vikram owns structure. Elena owns approvals. Nikhil owns AI design |
| MES | Tanvi makes data and Demo MES. Priya reads files and builds the service. Sanjay designs the connector. Ingrid judges the quality logic. Kavya tests as a user |
| Developers | Aman and Sara, backend. Naina and Ravi, screens |
| Designers | Maya, Leo, Zara: missing screens in phase 0, phase 4 screens |
| Vision AI | Aditi scores the AI. She never designs what she scores |
| Deployment | Yash runs Demo MES. Lars attacks phase 3 |
| Content for docs | Tara: one help page per phase |
| Business | contract and licence check, pilot terms |

---

## 15. Risks

| Risk | Phase | What we do |
|---|---|---|
| The contract or licence doesn't allow it | 0 | Check before code. If the answer is no, stop or change the product |
| Plants can't export their processes | 1, 5 | Ask the first interested plant for one export before phase 5 |
| Plants' tools don't accept imports | 3, 5 | File exchange, a person imports |
| A wrong change stops a line | 3, 5 | Replay, pre-prod, two approvals, watching, one press back, one non-critical station first |
| An AI draft looks right but isn't | 2 | Checks, replay, a person reads the difference |
| Demo MES grows into a real MES | 3 | Only what the connector needs. It is never sold |
| Studio slows the quality tools | all | WIP = 1. Swatantra sets the order in 0.4 |

## 16. How we know it works

| Measure | Phase | Target on fake data |
|---|---|---|
| Planted problems found, false alarms | 1 | all found, 0 false |
| Time to understand an unknown station | 1 | under 5 minutes (Kavya) |
| Change requests right on the first try | 2 | 8 of 10 |
| Wrong drafts passed as good | 2 | 0 |
| Forbidden releases that got through | 3 | 0 |
| Time to go back | 3 | under 1 minute |
| Steps saved per routine task | 4 | measured, then a target |

---

## 17. Disagreements, left visible

- **Kiran** would show phase 1 to plants before building phase 2: it is useful alone and cheap to change.
- **Nikhil** would build 2.4 (AI draft) before 2.3 (hand edit) for a stronger demo. Vikram and Elena hold the order above.
- **Elena** wants MFA before phase 3, even on fake data, so approvals are tested as they will really be used. Vikram accepts it before phase 5.
- **Sanjay** would ask a friendly plant for an export now: it answers the biggest unknown. Not possible before 0.1.

## 18. What we need from Swatantra

1. Start the contract and licence check (0.1).
2. Approve the screens, or list the changes (0.2).
3. Say who approves at each gate (0.3).
4. Say where Studio stands against finishing and linking the quality tools (0.4).
