# Quality Intelligence: MES team requirements and architects' plan · 22 Dec 2026

**Status: slice 1 (repair, R1 to R6) done on 22 Dec at Swatantra's request, except that R1 and R2 are still over the 1 s target. Slices 2 to 5 are proposed and wait for Swatantra.**
From: MES team (Rohan, Sanjay, Priya, Tanvi, Ingrid, Kavya). To: Architects team (Vikram, Kiran, Elena, Nikhil).
Asked by Swatantra: test Quality Intelligence from start to end, and tell the architects what is missing so they can plan it.
Voices in one session; no subagents were run. Fake data only.

## What we tested

A new empty database: all migrations to 0021, demo users, four weeks of plant files (weeks 47 to 50), then four customer complaints raised over the API. One of them went all the way to a closed 8D with real AI drafts.

| Check | Result |
|---|---|
| Four weekly files checked and loaded | Pass, 7 to 8 s each |
| Suspect range against the answer key | Pass, 3 of 3 (T-42, B-07, nut lot CL-3129) |
| Mistyped serials blocked | Pass (CC-2026-136) |
| Find cause against the answer key | **2 of 3.** The nut lot is missed (R4) |
| Crack complaint: contain, causes, AI D2 and D4, submit, approve, actions, close, PDF and Word | Pass |
| Quality engineer can't approve; supervisor can't submit; closing blocked while sorting is open | Pass |
| Another company sees none of it | Pass |
| 19 screens in light and dark, plus 1024 and 768 px | No errors, no sideways scroll, no automatic accessibility findings (WCAG 2 A and AA) |
| Ten questions to the Quality agent | 5 answered well; 5 not, although the app holds the data (R7) |

## Part 1. What the MES team needs

### A. Repair: wrong or slow today

| # | Need | Evidence | Done when |
|---|---|---|---|
| R1 | **Opening an NCR's trace is slow** | 4 to 7 s with four weeks loaded. Turning off the database's JIT compile brings it to about 2.4 s, so that is only part of it | Under 1 s with 4 weeks loaded, same answers as before |
| R2 | **Process capability is slow** | 1.25 s for the list, measured while other tests ran | Re-measured on a quiet machine; under 1 s |
| R3 | **The final 8D contradicts itself** | D2 says "Containment is open: 0 of 3 tasks done" while D3 says "3 of 3 done", in the Word report and the customer's form of a closed NCR. The AI wrote a count that later changed | D2 never holds a count that can change after it is written, or the engineer is asked to refresh it before submitting |
| R4 | **A real cause is listed as ruled out** | CC-2026-135: nut lot CL-3129 is on all 6 returned parts and is the true cause. It is also on 58% of good parts, so the app says "could be chance" and offers no cause | It says "not proven" instead of "ruled out", and suggests the check that would prove it (here, a thread gauge check of the lot). The case joins the evals |
| R5 | **An inspector's ID goes to the customer** | "OP29" is in the PDF, the Word report and the customer's form | Swatantra and Elena decide. Our view: keep it inside the plant, print "one inspector" outside |
| R6 | **Stale docs and test** | The drift docs page still says "Planned". One docs browser test looks for a card removed on 20 Dec | Both corrected |

**Repair, result (22 Dec, full backend suite passes):**

| # | Result |
|---|---|
| R1 | About 2 s (was 4 to 7), same ranges. Under 1 s needs stored results or an index, a structural choice |
| R2 | The main query takes 1.6 s on its own, so the page is still over 1 s. Same choice as R1 |
| R3 | Fixed. Drafts no longer get the task count; only D3 shows it, live |
| R4 | Fixed. "Not proven" is its own card and says how to settle it. The complaint isn't in the evals yet |
| R5 | Fixed as the MES team proposed: "Inspector A" in the PDF, Word report and customer form; real IDs stay in the app |
| R6 | Fixed |
| New | Pareto, find cause and the drift and capability query could hang right after a load, before Postgres had counted the new rows. Fixed |

**Decisions**
- *JIT is off for every tenant transaction,* not only Pareto. Why: it slowed every heavy plant query and helped none we timed.
- *Whole-history reads run without nested loops and with 64 MB to sort in* (`mesdata.vocabulary.bulk_read`). Why: with no row counts Postgres picks a plan that runs for minutes. Rejected: ANALYZE after each load, because the app's database role may not run it.
- *People are renamed when the report is made,* not in the saved findings. Why: the plant still needs to know who to train.

**Learnings**
- Time a page straight after a load too, not only once the database has settled.
- A count that can still change doesn't belong in a text that is written once.

### B. Connect: the tools don't know about each other

Today Drift can raise an NCR, Pareto opens a part's history, and Supplier opens its NCRs. The rest are dead ends.

| # | Need | Example |
|---|---|---|
| R7 | **The Quality agent reads every quality tool** | It can't say what makes most rejects, which defect is rising, the Cpk at ST20, or which supplier has the worst PPM. "What needs my attention?" left out five open drift warnings |
| R8 | **The agent is on every quality page** | It shows only on Home and the NCR pages |
| R9 | **One click from a finding to the next step** | Pareto defect → raise an NCR, or see its NCRs. Capability row → its drift warnings and raise an NCR. Drift warning → its Cpk |
| R10 | **The 8D shows what the other tools know** | While finding the cause of a crack: ST20 drifted on 20 Nov, Cpk 0.11 on T-42, cracks are the biggest defect |
| R11 | **The hub says what is wrong** | Supplier, Capability and Pareto tiles show no live line; NCR, Traceability and Drift do |
| R12 | **Supplier PPM is not silently zero** | It counts only NCRs where someone marked the supplier. If nobody did, every supplier shows 0 PPM and looks perfect. Ask at "confirm causes", and show how many NCRs are unmarked |

### C. Next level: AI on top of connected tools

| # | Need | Who does what |
|---|---|---|
| R13 | **Station history**: one timeline per station with tool changes, lots, drift, alarms and rejects | Code only |
| R14 | **Investigation brief**: "what changed before the defect started", every line cited | Code picks the events and runs the chance check; AI writes the words; a person accepts |
| R15 | **Morning brief**: the three things to look at today, across all tools | Code ranks; AI writes; every line links to its tool |
| R16 | **Similar past cases** | Same company only; says why each one matched |
| R17 | **Setup assistant** for a new plant's files | AI suggests the mapping; a person confirms each one |

## Part 2. How the architects plan it

**Vikram:** the tools must not import each other in a web. Each keeps its own `service`; one thin read module asks them all and returns the same shape: *what, where, when, how bad, link*. The agent, the hub, the 8D panel and the morning brief all use it. *Risk:* it grows into a second copy of every tool's rules. It may only read and sort, never recalculate.

**Nikhil:** this fits ADR-017. The agent already gets facts from code and cites them, so the new tools become more sources, not a new agent. It needs an amendment to ADR-017 and new eval questions first. *Risk:* more sources means longer prompts and slower answers (2 to 12 s today). Fetch only the tools a question needs.

**Kiran:** repair first. A slow trace and an 8D that contradicts itself would hurt a pilot more than any missing feature.

**Elena:** R5 before any customer-facing report. Similar cases stay inside one company. Nothing ranks a person. Real plant data still waits for her gate.

```mermaid
flowchart LR
  D[Drift] --> F[Quality findings<br/>read only]
  C[Capability] --> F
  P[Pareto] --> F
  S[Supplier] --> F
  N[NCR and 8D] --> F
  F --> H[Hub tiles]
  F --> E[8D: what other tools know]
  F --> A[Quality agent]
  F --> B[Investigation and morning briefs]
```

### Recommended order (one at a time)

| Slice | Covers | Owner | Figma first? | Verified by |
|---|---|---|---|---|
| 1. Repair | R1 to R6 | Sara, Aman, Ingrid; Tara for docs | R4 and R5 wording only | Same answers as before, times under 1 s, the four complaints again, evals |
| 2. Agent sees everything | the findings module, R7, R8 | Aman, Nikhil; Aditi for evals | No new screen; the button appears on more pages | The ten questions plus 20 new ones with an answer key |
| 3. Links | R9 to R12 | Naina, Ravi; Maya and Leo | **Yes** | Kavya walks from a Pareto bar to a closed 8D without the menu |
| 4. Station history and investigation brief | R13, R14 | Priya, Nikhil | **Yes** | Planted events are the answer key |
| 5. Morning brief | R15 | Nikhil, Naina | **Yes** | Ranked against the planted weeks |
| Later | R16, R17, PFMEA | own plans | Yes | Second plant (HSG-40) |

**Rejected:**
- *Tools importing each other directly:* quick now, tangled with six tools.
- *A new agent that queries the database freely:* its numbers couldn't be checked, which breaks ADR-017.
- *AI briefs before the links:* the brief would stop at facts the user can't open.

**Disagreements, left visible:**
- Sanjay still wants the setup assistant (R17) earlier: no plant gets past onboarding without it.
- Kavya would do the links (slice 3) before the agent (slice 2).

## Swatantra decides

1. The order above, starting with slice 1. D-020 already puts linking after the quality tools, and Pareto is now built.
2. R5: whether "Inspector A" is what customers should see (built that way; easy to change).
3. The one read-only findings module (structural; it gets its own ADR once agreed).
