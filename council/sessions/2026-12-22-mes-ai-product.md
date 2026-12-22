# Product brief · 22 Dec 2026 · an AI layer over a plant's existing MES tools

Asked by Swatantra: "read the sources and think of a product we can build with AI for MES under
Ruveqalabs, to bring MES clients on board. Make MES authoring and floor tools simpler for users by
implementing AI." Then: **"we don't have to replace anything; we build products over the existing tools."**

Seats: Kiran (product), Vikram (architecture), Elena (trust), Nikhil (AI), with Rohan and Sanjay (MES).
Status: **proposal, for Swatantra's decision.** Nothing is built.

**Boundary:** public sources and our own fake data only. The product is vendor-neutral, built on
ISA-95 / B2MML. It never copies or reads the inside of any vendor's tool, and nothing comes from
Swatantra's employer or its clients.

## What the sources teach us

| Source | What it shows | What it means for us |
|---|---|---|
| Dassault, AI agents and LEO (DELMIA R2027x) | Natural-language assistants for **engineers**: work instructions, machine setup, bulk parameter updates. Experts approve. Benefits are vendor estimates, not measured | The vendor is aiming at engineering authoring, not at the people running the MES day to day |
| Andea MES IQ | Chat inside the MES for every role. **Reads** OEE, trace, Pareto and revision comparisons; **writes** NCRs, scrap, holds and work-order splits within the user's MES rights, with an audit trail. Sold as a ~9-week **implementation service**; the savings are illustrative | "Chat that does MES transactions" exists already, as custom project work per plant |
| MESA (Automation World, Feb 2026) | RAG as the brain, MCP as the hands. **Read first**; writes only where a workflow exists; recipe or setpoint changes go in as an **approved change request, not a direct change** | Pilots stall at the "action gap" of integration and permissions |
| Manufacturing Today, five controls | **Prepare vs commit.** The agent has its own least-privilege identity; documents it reads are evidence, not instructions; hard limits are enforced by the MES, not the model; an independent stop plus tamper-evident logs | Our default: the AI prepares, a person commits in their own MES |
| Chat with MES (JMS 2025) | Could not be read (the site's certificate failed). Known only from its abstract: an LLM agent runs an MES; transactions are the hard part | Not used beyond the abstract |

**The gap nobody fills:** the *people who build and maintain* the MES logic. Process engineers and
MES developers inherit years of process definitions that nobody fully understands. Each change is
slow and risky, and testing it is manual. Dassault aims at product engineering, and Andea at
running the plant. Nobody makes the existing process logic easy to **understand, change safely and
test**, across any MES vendor.

## The product: Ruveqalabs MES Companion

It sits beside the plant's MES. It replaces nothing and writes nothing to production on its own.

| Part | For | What it does | Reads | Writes |
|---|---|---|---|---|
| **1 Explain** | MES and process engineers | Load an exported process definition. The AI explains each step in plain English, draws the flow, and flags problems: a check with no limit, a hold with no release, a dead branch, a duplicate step, a station with no quality check. It compares two revisions in words. | the export file | nothing |
| **2 Change** | MES and process engineers | The engineer types the change ("add a torque check at ST20, stop parts under 24 Nm"). The AI drafts the change spec, test cases and impact (which products, stations and open orders), and replays it on past plant data ("this would have stopped 37 parts last month"). The engineer builds it in their own tool; an architect or head approves (D-008 rule). | export + plant data | a change request document |
| **3 Floor helper** | Operators and supervisors | When a part is stopped or a screen shows an error: why, and what to do next, from SOPs, the process definition and history, with each line cited. Rare tasks ("how do I split a lot?") explained step by step. | SOPs, process, history | nothing |
| **4 Prepare** (later) | Supervisors, QEs | Drafts a hold, NCR or containment task; the person commits it in their MES | MES data | a draft only, until a client's MES allows more |
| **Quality loop** (we already have it) | QEs | A closed 8D suggests the station check, and Part 2 turns it into a change request | 8D | change request |

**Why it wins clients:**
- **Parts 1 to 3 need no write access** and no integration project, only an export and documents. That's the opposite of a 9-week service, and the easiest yes an IT/OT team can give.
- **Vendor-neutral:** plants with two MES vendors, or a home-grown one, get one tool.
- It joins with what we already have. A Ruveqalabs 8D becomes a tested change request, which no MES chat tool does.
- It uses our existing rules: cited sentences, evals with answer keys, the audit trail, a person approves.

## Architecture (Vikram, Nikhil)

```mermaid
flowchart LR
  X[Process export<br/>B2MML or the client's own file] --> N[Normaliser to ISA-95 work definitions<br/>code]
  N --> G[(Process graph<br/>tenant table, forced RLS)]
  S[SOPs and work instructions] --> R[(Retrieval: pgvector)]
  M[(Plant data, mesdata)] --> P[Replay on past data<br/>code]
  G --> A[ai_gateway: explain, draft change<br/>typed outputs, cited to element ids]
  R --> A
  P --> A
  A --> U[Explain, Change and Floor helper screens]
  U --> C[Change request<br/>approved by architect or head]
```

- **Code does:** parsing, the flow graph, rule checks (a hold with no release, a check with no limit), replay counts, impact lists.
- **AI does:** words. It explains steps, turns an English request into a structured change, and answers floor questions. Every sentence cites a process element id or an SOP paragraph, and code checks the citation (ADR-017).
- **Adapters:** one parser per export format. We start with B2MML / ISA-95 on fake data. A vendor-specific parser is written only from a client's own sample, under that client's licence, after the contract check.

## What we took from Swatantra's earlier spec

Input only: "AI-Native MES Process Builder — Master Technical Specification" (his own earlier
research, a PDF in Downloads, not in the repo). Read on 22 Dec 2026, and nothing in it was relied
on as fact.

**Taken (vendor-neutral ideas):**
- **"AI compiles, determinism runs":** the AI writes drafts, and code checks and runs them. No AI inside a running station. This is the same as our "numbers from code" rule.
- **A typed process graph with explicit variables.** This becomes the internal form the normaliser produces from any export, so hidden state shows up as a finding.
- **Rule checks done by code, adapted from its V1 to V7:**
  - every step reachable, with no dead ends
  - every loop has a counter and an exit
  - every signal or tag the process reads exists
  - every check handles both pass and fail
  - releasing a hold or bypassing a failed check needs a named approver
  - expressions are safe
  - variables are declared and of the right type

  These become Explain's findings and Change's gate, with no AI involved.
- **Dry run and visual diff before approval.** This adds to Change's replay on past data.
- **Pilot shape:** a test system and one quality station, never a live line.
- **Pilot measures:** change-request lead time, problems caught before release, training time on a new screen, and time to draft an 8D. They have to be measured, because the spec's figures (for example "under 15 minutes") are estimates.
- **For any later write step:** operator identity passed through, idempotency keys, and writes only through the MES's own published services. These match the "five controls" source.

**Not taken, and why:**
- **The replacement strategy:** a "strangler fig", a "full replacement moat", our own runtime running stations, and PLC writes. Swatantra's rule of 22 Dec is that we build over existing tools and replace nothing. Running stations and writing to PLCs would also make us the safety-critical system.
- **Part 1, the inside of one vendor's product:** its runtime engines, internal data passing, components and packaging. We cannot tell which of it is public. Under the employer boundary it is left out completely, and nothing in this brief depends on it.
- **The vendor-specific bridge:** generic operations deployed inside the vendor's MES. It waits for D-008 condition 1 and a client who owns the licence.
- **Its stack and schema:** password login (we use Employee ID, ADR-012), tables without `tenant_id` and RLS (CLAUDE.md rule), and its model name. Our stack and rules are already set.

## Vendor APIs (asked by Swatantra: "what about Apriso APIs?")

**Public knowledge:** Apriso can be reached from outside through SOAP and REST web services. Andea's
page says its assistant connects to Apriso "via MCP servers to REST/SOAP APIs or direct DB". The
detailed API reference and a test system come with a licence.

**Where an MES API fits the product:**
- **Read** (live order, part, genealogy and queue context) feeds Floor helper and Change's impact list, instead of waiting for an export.
- **Prepare / commit** (hold, NCR, scrap, confirm) is Part 4. Writes go only through the vendor's published transactions, never straight into its database, so the MES's own checks, audit and ERP sync stay intact.
- **Explain** stays on export files until we know an API can return process definitions. We don't assume it can.

**How we build it:** one vendor-neutral `MesAdapter` interface (read context, prepare hold, prepare NCR, ...), with a **mock adapter on our fake MES** first. Each real adapter (Apriso or any other) is written later from the vendor's official docs and **a client's own test system, under that client's licence**, after D-008 condition 1. No direct database reads in the product: they can break the vendor's support terms and skip its permissions.

**What we don't do:** use anything Swatantra knows of the Apriso APIs from his work, or test against his employer's or its client's systems.

## Trust (Elena)

- Prepare, never commit. The product holds no write credentials to a client MES in parts 1 to 3.
- Process files and SOPs are the client's IP: tenant-only, forced RLS, never used to train, never shown to another tenant.
- Text inside documents is evidence, not instructions. A line in an SOP can't make the AI do anything (prompt-injection test cases in the eval).
- Every AI draft and every approval is recorded, human and AI kept apart.

## First slice, if approved (Kiran)

**Explain, on fake data, read only.**
- **Tanvi:** 3 fake process definitions in B2MML style: a clean one, a messy legacy one, and one with two revisions. 8 planted problems with an answer key.
- **Priya and Aman:** the normaliser and graph, plus the rule checks.
- **Nikhil:** the explain prompt with citations; **Aditi** owns the eval.

**Done when:**
1. All 8 planted problems are found, and no false ones on the clean file.
2. Every sentence cites an element id that exists, and the code rule checks (the seven above) pass their own unit tests.
3. The revision comparison names every planted change.
4. Kavya, acting as a new MES engineer, explains the messy process correctly after reading the output.
5. No client data is involved.

**Cost (estimate, not measured):** cents per explained process.

## What must be true before any code (D-008)

Rlabs Studio's start conditions apply, and the first one matters most here:
1. **Employment contract and vendor licence terms checked** (Business team, then a lawyer). This product sits next to Swatantra's day job, so it is a must.
2. ~~First 8D pilot running~~, 3. ~~a plant asks~~: Swatantra may choose to lift these two for a fake-data slice. **They stay unless he says so.**

It also competes with D-020 (quality tools first, then link them). Kiran's view: the Explain slice is small and uses different people (Tanvi, Priya, Nikhil), but WIP = 1 for the developers still holds.

## Disagreements, left visible

- **Vikram:** fold this into Rlabs Studio as its new first part, so it's one product, not two.
- **Kiran:** call it MES Companion for sales and keep Studio as its change-and-rollout part.
- **Sanjay:** start with Floor helper. Operators are the most users, and it's the easiest demo.
- **Rohan:** Explain first. Engineers are the buyers and the ones who feel the pain.
- **Elena:** nothing until the contract check is done, whatever the order.

## Sources

- [Dassault: AI agents turn industrial AI into trusted industrial action](https://www.3ds.com/products/delmia/blog/ai-agents-turn-industrial-ai-trusted-industrial-action/) (vendor)
- [What's new in DELMIA R2027x](https://www.3ds.com/products/delmia/3dexperience-delmia/latest-release) (vendor)
- [Andea MES IQ](https://www.andea.com/delmia-software/aprisoiq-ai-chatbot-for-ai-enhanced-mes-in-manufacturing) (vendor)
- [MESA: moving AI from chatbots to action (Automation World)](https://www.automationworld.com/analytics/article/55358665/mesa-international-moving-ai-from-chatbots-to-action-in-manufacturing)
- [Five controls manufacturers need before AI agents act](https://manufacturing-today.com/tech-brief/ai-agent-security-manufacturing-controls/)
- Chat with MES, JMS 2025: not read (certificate error); abstract only.
