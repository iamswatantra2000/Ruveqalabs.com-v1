# Rlabs Studio, phase 1: explain, change, prove, release

22 Dec 2026 · Architects (Vikram chairs, Kiran, Elena, Nikhil) and Designers (Maya chairs, Leo, Zara), with Tanvi, Sanjay and Kavya from MES.
**Status: designed, for Swatantra's approval. No app code yet** (D-008 condition 1: contract and licence check).
Figma: https://www.figma.com/design/Rh1QdKX2oHnnPDNwBLaf1N?node-id=11-3 (page "Phase 1 · Screens", start at "1 · Home").

## What Swatantra decided for this phase
1. It must cover what a process authoring tool is **for**: building and changing processes, not only reading them.
2. Fake MES data may be created to test it.
3. Studio connects to the plant's tool by **MCP or another connector** and finishes the work itself.
4. A **senior person approves** before pre-prod, and again before production.

> **Since 22 Dec:** Studio is for IT only (role "MES engineer"), and live MES data is the target once connected. See section 0 of the development plan.

## One line
An engineer says what should change. Studio explains, drafts and tests it, and puts it live through the plant's own tool. A senior person decides twice.

## The flow
```mermaid
flowchart LR
  A[Load or read<br/>a process] --> B[Explain<br/>code finds, AI words it]
  B --> C[Ask for a change<br/>or edit by hand]
  C --> D[Draft<br/>AI, piece by piece]
  D --> E[Seven checks + replay<br/>code]
  E --> T[Test environment]
  T --> G1{{Senior approves}}
  G1 --> P[Pre-prod]
  P --> G2{{Senior approves}}
  G2 --> L[Production]
  L --> W[Watch first 50 parts<br/>one press back]
  G1 -. sent back .-> C
  G2 -. sent back .-> C
```

## Does it cover Process Builder's job?
From the public descriptions in `design-squad/rlabs-studio/research-existing-tools.md`.

| Its job | Phase 1 | Screen |
|---|---|---|
| Model a process as a picture | Yes | 5, 12, 16 |
| Build logic: checks, branches, loops | Yes | 12, 13, 14 |
| Pass values between steps | Yes, and it shows where each value goes | 6 |
| Reuse ready-made blocks | Yes, the plant's own blocks come first | 14 |
| Design operator screens | Yes | 15 |
| Queries and code | **Partly:** simple code yes (24); queries only by picking one the plant already has | 5 (Rules), 13, 14, 24 |
| Test | Yes | 17 |
| Versions, release and going back | Yes, for one plant | 8 to 10, 19 to 23 |
| Background jobs and links to other systems (ERP) | **No**, later | none |
| Rollout to many plants | **No**, later (D-008 order 3) | none |
| Several languages on operator screens | **No**, later | none |

So phase 1 covers the main job for one station at a time. It can't yet stand in for every task.

## Screens (30, light and dark, clickable)
| | Screens |
|---|---|
| Start | 1 Home · 2 Reading the file · 3 File can't be read · 4 Line overview |
| Understand | 5 Explain (What it does, Data, Rules, Screen) · 6 Follow a value |
| Compare | 7 Choose versions · 8 Not the same · 9 Changed parts · 10 Same |
| Change | 11 Ask · 12 Draft · 13 Edit by hand · 14 Add a step · 15 Operator screen · 16 New station |
| Release | 17 Test result · 18 Connect your MES · 19 Release path · 20 Approve for pre-prod · 21 Approve for production · 22 Live and watched · 23 Sent back |
| Added 22 Dec | 24 Write a step as code · 25 Approvals · 26 Nothing waiting · 27 No access |

## Connector (Vikram, Sanjay)
One `MesAdapter`, three ways in: **MCP server**, web services (REST or SOAP), file exchange. Studio sees the same short list of actions in all three:

| Action | Test | Pre-prod | Production |
|---|---|---|---|
| `list_processes`, `read_process`, `read_past_parts` | yes | yes | yes |
| `import_process(package)` | yes | needs approval 1 | needs approval 2 |
| `activate(version, time)`, `go_back(version)` | yes | needs approval 1 | needs approval 2 |

- Nothing else exists on the list: no free query, no direct database write, no machine write.
- **Open question that decides real use:** does the plant's tool allow a process to be imported from outside, and does its licence allow a connector? We found no public answer. If not, file exchange, with a person importing it.
- First connector: Demo MES, as an MCP server we write.

## Approval (Elena)
- **Approval is enforced by the connector, not by the screen or the AI.** An approval is a signed record: this package (by its fingerprint), this environment, this person, valid for a limited time, used once. The connector refuses an import without it. One changed character means a new approval.
- The author can't approve their own change. The AI has no approval action and no key to pre-prod or production.
- Text inside a process file is evidence, never an instruction to the AI.
- Going back to the last version is covered by the production approval, so nobody waits when something breaks.
- Every step is logged, people and AI apart.
- **An Employee ID alone is too weak for this:** it is the whole sign-in today (ADR-012). Approving for a real plant needs the second check (MFA, D-013) first. On Demo MES it is fine.

## AI (Nikhil)
Code finds problems, runs checks and replays. AI explains, drafts and words results. Drafts are built piece by piece: values, steps, what happens on a fail, screens. Every AI text is marked and cites its steps. At most two automatic repairs, then a person.

## Fake data (Tanvi): `database/seeds/demo_mes`
Five stations, 31 steps, 3 planted problems, four versions of the torque station, 4,812 past parts, one broken file. `check.py` passes all 11 checks.
The Compare and Test numbers on the screens come from it: version 8 stops for good at part 217 on 25 Nov 10:05; 9 parts change with the limits; the upgraded version 7 behaves the same; version 9 holds twice and carries on.
**Only illustrations, not in the data:** the weigh station (16), the pre-prod run of 344 parts (21) and the first 50 live parts (22).

## Build order, once code may start (WIP = 1)
| # | Slice | Done when |
|---|---|---|
| 1 | Read + Explain | the 3 planted problems found, none on the clean stations; every sentence cites a real step; broken file explained |
| 2 | Compare | all numbers match `answer_key.json` |
| 3 | Draft + edit + prove | "fix the hold" gives a version with no findings, 2 holds and no dead stop; 10 change requests in the test set |
| 4 | Demo MES connector (MCP), Test only | import, read back, identical |
| 5 | Approvals + pre-prod + production + go back | import without approval refused; reused, expired or edited approval refused; author refused; go back works |

## Disagreements, left visible
- **Kiran:** this is five slices, not one phase; show plants slices 1 and 2 on their own.
- **Elena:** no real pre-prod or production before MFA.
- **Sanjay:** if tools don't accept imports, slice 5 at a client becomes "a person imports the file".
- **Kavya:** the approval page is clear; she wants the shift lead told before a change goes live.

## For Swatantra
1. Approve the screens.
2. Who approves at a plant: one person for both gates, or a different one for production? (Open since D-008.)
3. Start the contract and licence check, so slice 1 can begin.
