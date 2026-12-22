# Rlabs Studio: product document

22 Dec 2026 · **Status: draft for Swatantra's approval.** Written by the Architects team (Vikram chairs; Kiran, Elena, Nikhil) and the MES team (Rohan chairs; Sanjay, Priya, Tanvi, Ingrid, Kavya). The design system is in `design-squad/rlabs-studio/`.
Section on the portal: **MES Intelligence → Rlabs Studio** (next to Quality Intelligence).
Inputs: D-008 (Studio "later", approval rule), the MES gaps meeting (`council/sessions/2026-12-22-mes-gaps-and-ai.md`), the product brief (`council/sessions/2026-12-22-mes-ai-product.md`), and Swatantra's earlier spec (input only, vendor-neutral parts).

> **Since 22 Dec 2026 (D-029):** Studio is **only for IT people** who work on process authoring and client tools. Parts 4 (Floor helper) and 5 (Shortcuts) below are for operators, so they are out of Studio. Live MES data is the target once a plant is connected.

## 1. One line

**Rlabs Studio makes a plant's existing MES simple.** Engineers explain, change and test process logic in plain English, and operators get help and one-confirm shortcuts beside the screens they already use. It replaces nothing: the plant's MES stays the system of record.

## 2. The problem (Swatantra's words, then the evidence)

> "Process authoring tools and desktop clients are old and boring. People waste their time on them, doing the same things again and again. I want to fix it."

| Who | What wastes their time today |
|---|---|
| **MES / process engineer** | Inherited process logic nobody fully understands. Hidden variables and side effects. Every change means clicking through many screens, then testing by hand on a test system. The same edit copied station by station. |
| **Operator / supervisor** | Routine tasks that take many screens: move a lot, hold parts, split an order, reprint a label, close a batch of orders. A part stopped with no clear reason why or what to do next. |
| **Quality engineer** | A solved 8D that never becomes a check at the station, so the same defect comes back. |

Evidence (public, directional): MES runs in 93% of manufacturers but is fully integrated in only 23% (Rockwell 2026). MES projects take 18 to 36 months to first go-live. Engineers act as "human middleware". AI pilots stall at the "action gap" (MESA 2026). Sources are in the two session files above.

## 3. The rule that shapes everything

**Build over existing tools; replace nothing** (Swatantra, 22 Dec 2026). From that:
1. The plant's MES keeps running stations, transactions, ERP sync and audit. Studio never runs a station.
2. **AI drafts, code checks, a person approves** (D-008 approval rule, binding). AI never approves or applies a change.
3. **Prepare, then commit.** Studio prepares transactions; a person commits them, and the MES's own published services carry them out with its own checks.
4. **No AI in a running line.** AI works at design time (explain, draft) and exception time (why stopped, 8D), never inside a station's live cycle.
5. **Vendor-neutral.** One adapter per MES, built on ISA-95 / B2MML. No vendor's internals are copied. Nothing comes from Swatantra's employer or its clients.

## 4. The fake MES we build first: "Demo MES"

We can't use a real company's MES, so we build one that behaves like one and put Studio on top of it, exactly as it would sit on a client's.

**What it is:** a separate small service (`fake-mes/`, its own database), not part of the Ruveqalabs backend. Studio reaches it **only** through the adapter, as it would reach a real MES. It runs the existing fake company (Demo Brackets, plant MNS, Line 3, BRK-220), so Quality Intelligence's data and Studio's data are the same plant.

```mermaid
flowchart LR
  subgraph FAKE["Demo MES (fake-mes/, separate service)"]
    MD[Master data<br/>ISA-95 sites, lines, stations<br/>products, BOM, routings]
    PD[Process definitions<br/>steps, checks, branches, variables<br/>its own export format, with planted mess]
    RT[Station simulator<br/>work orders run, operators act<br/>measurements, holds, scrap]
    API[Published services<br/>read context · start/complete op · log measurement<br/>hold · NCR · scrap · import definition<br/>roles, idempotency keys, its own audit]
    MD --> RT
    PD --> RT
    RT --> API
  end
  RT -- plant exports, as today --> QI[Ruveqalabs Quality Intelligence<br/>7 MES tables]
  API <--> AD[Studio MesAdapter<br/>fake_mes adapter]
  PD -- export file --> AD
  AD --> ST[Rlabs Studio]
```

| Piece | What it does | Why it matters |
|---|---|---|
| Master data | ISA-95 hierarchy, products, BOMs, routings | Studio learns the plant the way it would at a client |
| **Process definitions** | Steps, checks, branches and variables in Demo MES's own export format. Some are clean; some are "legacy", with hidden variables, a hold that's never released, a check without a limit, a dead branch, a station copied 6 times with one difference | The answer key for Explain and Verify: every planted problem is known |
| Station simulator | Runs orders through the definitions; simulated operators do routine tasks; writes the same plant exports Quality Intelligence already loads | One plant feeds both products; replays use real-looking history |
| Published services | A REST API with roles, idempotency keys and its own audit log; refuses bad transactions as a real MES would | Proves "prepare, then commit" and the five controls without any vendor |
| **Classic path log** | For each routine task, the screens and clicks it takes in a plain Demo MES client | Baseline for "time saved": Studio's steps vs the classic path |

**Rules for Demo MES (Rohan, Sanjay):**
- Its format and API are our own design on ISA-95 / B2MML ideas, deliberately not shaped like any vendor's product.
- Tanvi generates it with a seed, so every run gives the same data and answer keys (like `demo_brk220`).
- It never becomes a product. If a client asks for "your MES", the answer is no (D-008: Studio adds to an MES).

## 5. The product: six parts

| # | Part | For | What it does | Writes |
|---|---|---|---|---|
| 1 | **Explain** | Engineers | Load a process (export or adapter). Studio draws the flow, explains each step in plain English with citations to step IDs, and lists findings: hidden variables, dead branches, a check with no limit, a hold with no release, a copy with one difference. Compares two revisions in words. | nothing |
| 2 | **Verify** | Engineers | Seven checks done by code (no AI), before any change goes anywhere: every step reachable; every loop has a counter and an exit; every signal it reads exists; every check handles pass and fail; releasing a hold or bypassing a failed check needs a named approver; expressions are safe; variables declared with the right type. Plus a **replay on past data** ("this change would have stopped 37 parts last month"). | nothing |
| 3 | **Change** | Engineers | Type the change in English ("ST20: torque 43 to 47 Nm, scan the bolt lot first, lock after 2 fails"). Studio drafts the new definition as a **diff**, with test cases and impact (products, stations, open orders); Verify runs on it; then an architect or head approves. **Bulk:** "apply this to all 6 copies" makes one change request, not six edits. On Demo MES, an approved change is imported through its API. At a client it goes out as a change package for their tool, or through the vendor's import service where the licence allows. | a change request; import only after approval |
| 4 | **Floor helper** | Operators, supervisors | Beside their existing screen (tablet): why a part was stopped and what to do next, from the process definition, SOPs and history, with each line cited. Rare tasks explained step by step. | nothing |
| 5 | **Shortcuts** | Supervisors, operators | One sentence for a routine multi-screen task ("move lot L-123 to WH-2 and hold the 3 open orders"). Studio **prepares** the transactions as a list; the person checks it and confirms once; the MES carries out each one with its own checks. Saved shortcuts can be reused by the team. | prepared transactions, committed by a person |
| 6 | **Closed loop** | Quality engineers | A closed 8D in Quality Intelligence suggests the station check that would have caught it; Change turns it into a change request (D-008 order 1). | change request |
| later | Multi-plant rollout | Heads of engineering | One standard plus each plant's differences, finds stations with the same risk, rollback (D-008 order 3) | change requests |

**Added after the tool research** (`design-squad/rlabs-studio/research-existing-tools.md`, 22 Dec):
- Explain shows where every variable is set and read.
- Each step is one card with four tabs: What it does, Data, Rules, Screen.
- Change is one page from draft to hand-over, and suggests the plant's own blocks first.
- Floor helper shows one task at a time.
- No time saving is claimed until S0 has measured it.

**Phase 1 is planned in `docs/plans/rlabs-studio-phase-1.md` (D-027), which wins where this document differs:** Studio finishes the work through a connector (MCP, web services or files) instead of leaving a package, with a senior approval before pre-prod and another before production.

**Proposed after the deep research** (`design-squad/rlabs-studio/ai-transformation-map.md`, waiting for Swatantra): one app with a Build room and a Work room; **Compare** (prove a new version behaves like the old one) joins Explain in S1; the AI drafts a change piece by piece, never in one go.

**What Studio never does:** run stations, write to PLCs, approve its own changes, commit a transaction without a person, or release, scrap or decide what happens to a suspect part on its own.

## 6. How it works (Vikram)

```mermaid
flowchart TD
  subgraph SRC["Plant's existing MES (Demo MES first)"]
    EXP[Process export]
    SVC[Published services]
  end
  EXP --> NRM[Normaliser: export → typed process graph<br/>code, one parser per format]
  SVC <--> ADP[MesAdapter interface<br/>fake_mes now · vendor adapters later]
  NRM --> G[(studio: process graphs, versions<br/>tenant_id + forced RLS)]
  ADP --> CTX[Live context: orders, parts, queue]
  G --> VER[Verify: 7 checks + replay on mesdata<br/>code]
  G --> AI[ai_gateway: explain, draft change,<br/>floor help, shortcut plan<br/>typed outputs, cited]
  CTX --> AI
  VER --> CR[(Change requests, approvals<br/>tenant_id + forced RLS)]
  AI --> CR
  CR -->|approved| ADP
  AI --> PREP[Prepared transactions] -->|person confirms| ADP
```

- **Backend:** a new `studio` module in FastAPI, talking to other modules only through their services (CLAUDE.md). New tenant tables (process graphs, versions, change requests, approvals, prepared transactions, shortcuts) each get `tenant_id`, forced RLS and a policy in the migration.
- **Adapter contract** (`MesAdapter`): `read_context`, `list_definitions`, `export_definition`, `import_definition` (after approval only), `prepare(transaction)` and `commit(prepared, actor)` with an idempotency key, plus `capabilities()`, so Studio shows only what that MES allows.
- **Typed process graph:** our internal form. Every variable explicit, every edge labelled. It comes from the "explicit typed variables" idea in Swatantra's spec.
- **Frontend:** Next.js, under `/studio`, with its own design environment (`design-squad/rlabs-studio/`), still on Signal's base rules (no raw colours in `src/`).
- **Hosting:** same as today. Demo MES runs in Docker next to the stack. No new spend.

## 7. AI design (Nikhil)

| Task | Done by | Model (estimate) | Check |
|---|---|---|---|
| Parse, graph, 7 checks, replay, impact | **code** | none | unit tests + answer key |
| Explain a process | AI words on code-made facts | Sonnet tier (`claude-sonnet-5-5`, as in D-019) | every sentence cites a step ID that exists (code checks) |
| Draft a change from English | AI → typed diff (structured output) | Sonnet tier | the diff must pass Verify; up to 2 automatic repairs, then a person |
| Floor helper | retrieval over SOPs + definition + history, short answer | small model (Haiku tier) | cited; refuses when there's no source |
| Shortcut plan | AI → list of typed transactions from the adapter's capabilities | small model | every item valid against `capabilities()`; a person confirms |

- **Cost (estimates, to be measured as in D-019):** explain or change, about $0.02 to $0.05 each; floor answer, under $0.01.
- **Fallback:** with no AI, Verify, replay, diff and manual change requests still work.
- **Evals (Aditi owns):** an answer key per part on Demo MES (planted problems, expected diffs, expected transaction lists), plus prompt-injection cases (an SOP line telling the AI to act).

## 8. Trust (Elena)

- **Approval rule (D-008), binding:** no change reaches a production server until an architect or a named head approves it. Open questions kept from D-008: who approves at each plant, a second approver for safety-related stations, and emergencies.
- **Five controls:** Studio has its own least-privilege identity at the MES; the operator's identity travels with every committed transaction; documents are evidence, not instructions; hard limits are enforced by the MES, not by Studio; an independent stop, plus logs that keep human and AI actions apart.
- **Client IP:** process definitions and SOPs stay tenant-only, are never used for training, and never cross tenants.
- **No person blamed:** no screen ranks or names an operator.
- **Real client data:** only after Elena's gate, MFA and hosting are settled (D-020 note).

## 9. Slices (Kiran) · WIP = 1, each ends with passing tests

| # | Slice | Owner | Done when |
|---|---|---|---|
| S0 | **Demo MES**: master data, 6 process definitions (2 clean, 3 legacy, 1 with two revisions) with planted problems and an answer key; station simulator writing today's plant exports; the published API with roles, idempotency and audit; the classic path log | Tanvi (data), Priya (service), Sanjay (API design), Ingrid (realism) | Same output every run; the API refuses a bad transaction; Quality Intelligence loads its exports unchanged |
| S1 | **Explain** | Priya, Aman (normaliser, graph); Nikhil (prompt); Naina, Ravi (screens) | Every planted problem found, none on clean files; every sentence cites a real step; Kavya explains a legacy process correctly |
| S2 | **Verify + replay** | Aman, Sara | 7 checks each have failing and passing tests; replay counts match the answer key |
| S3 | **Change** (incl. bulk) + approval | Aman, Naina | The answer key's 10 change requests produce the expected diffs; nothing imports without approval |
| S4 | **Floor helper** | Nikhil, Ravi | Answers the 20 planted stop reasons with citations; refuses 5 unanswerable ones |
| S5 | **Shortcuts** | Aman, Ravi | 10 routine tasks prepared correctly; steps vs the classic path measured |
| S6 | **Closed loop** from 8D | Aman, Ingrid | 3 closed 8Ds produce the expected station checks |

**Measures (product, from S0's baseline):** change lead time; problems caught before release; steps per routine task vs the classic path; operator time to resolve a stop; 8Ds turned into station checks.

## 10. What must be true before code (D-008, unchanged unless Swatantra lifts it)

1. **Employment contract and vendor licence terms checked** (Business team, then a lawyer). This product sits next to Swatantra's day job, so this one is a must.
2. First 8D pilot running.
3. A plant asks for it.

**Allowed now:** this document, the design system and the Figma screens. These are public standards and fake data, with no code.
**Order against D-020:** the quality tools come first, then linking them. Studio's S0 can start only when Swatantra moves it ahead.

## 11. Disagreements, left visible

- **Vikram:** Demo MES must stay tiny. If it grows, we are building an MES by accident.
- **Sanjay:** start with Shortcuts after S0. It's the clearest "time saved" demo for operators.
- **Rohan and Ingrid:** Explain first, because engineers are the buyers.
- **Kavya:** Floor helper matters most to new staff.
- **Elena:** no code before condition 1, whatever the order.

## 12. Sources

- Public sources: `council/sessions/2026-12-22-mes-gaps-and-ai.md` and `council/sessions/2026-12-22-mes-ai-product.md`.
- Swatantra's earlier spec (input only): "AI compiles, determinism runs", the typed graph, the seven checks, dry run and diff, pilot shape and KPIs. Its replacement strategy and vendor internals are not used.
