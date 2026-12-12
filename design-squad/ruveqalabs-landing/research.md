# Research — Ruveqalabs landing page (ruveqalabs.com)

Owner: Maya (UX Strategist) · 2026-12-05 · Sources: brief.md + HUNT (hunt-maya.md). Anything not in the brief is marked **[assumption]** or **[confirm with spec tab]**.

## 1. Problem statement
A quality head at a Tier-2/3 automotive supplier needs to close customer complaints with a root cause the OEM accepts, because the plant's OEM rating depends on it, but today the evidence sits in the MES and the 8D gets written from Excel exports and memory, so the same defect comes back weeks later.

## 2. Users (visitors to this page)

| Visitor | Role in the deal | What they scan for | Context of use |
|---|---|---|---|
| **Quality head** (primary buyer) | Owns 8Ds, customer complaints, IATF audits | "Will the OEM accept the 8D? Can I trust it in an audit?" | Desktop at the plant office; sent the link by a peer or after an OEM escalation; 2–3 min skim, returns later |
| **Plant head** | Signs off; cares about rating, scrap, downtime | "Does this protect my OEM rating? Does it touch my lines or my MES?" | Phone between meetings (390 px matters), then desktop |
| **Owner / MD** | Final money call | "What does it cost, what is the risk, who else uses it?" | Phone, forwarded link; short attention |
| **Quality engineer** (daily user, influencer) | Writes the 8D, pulls MES data | "Does it save me the Excel work? Will it make me look wrong?" | Desktop; reads the 8D Copilot section in detail |

Personas (6 lines each)
- **Rakesh, Quality Head, Manesar, 400-person bracket supplier [assumption: name/size illustrative].** Goal: close OEM complaints fast with an 8D that survives audit. Context: desktop, after a complaint call, under time pressure. Frustrations: evidence spread over MES, Excel and people's heads; same defect repeats. Tech comfort: medium; Excel expert, wary of "AI". Decides on evidence and on what peers use. Will not leave an email unless the page feels serious.
- **Priya, Quality Engineer, Pune [assumption].** Goal: get from complaint to containment range and root cause without days of exports. Context: desktop on the shop floor office, interrupted often. Frustrations: manual genealogy, guessing the suspect range, rewriting old 8Ds. Tech comfort: high. Fear: an AI draft she has to defend but did not check. Wants to see the real screen, not marketing art.

## 3. Jobs to be done (landing page visitor)
1. **Quality head:** When an OEM complaint lands at 8:30 am, I want to see that this tool finds the suspect range and root cause from my own MES data, so I can trust it before I ask my team to try it.
2. **Quality head:** When I picture an IATF auditor reading an AI-written 8D, I want to see that every line points to a record and an engineer signs it, so I can defend it.
3. **Plant head:** When someone proposes "AI on the MES", I want to know it is read-only and the data stays in India or on our servers, so I can say yes without an IT fight.
4. **Owner:** When I get forwarded this link, I want to understand in 10 seconds what it protects (our OEM rating) and what it asks of us, so I can decide whether my quality head spends time on it.
5. **Quality engineer:** When I read the product section, I want to see the real steps (trace, contain, compare, draft), so I can judge whether it removes my Excel work.
6. **All:** When I decide to act, I want to join with one work email and know what happens next, so I am not dragged into a sales call I did not ask for.

## 4. Top 3 objections (ranked) and how the page answers each

| # | Objection (in their words) | Where the page answers it | How |
|---|---|---|---|
| 1 | "AI makes things up. I can't put a guessed root cause in front of the OEM or an auditor." | S02 card, S06 step 6–7, S08, S11 | Citation chip next to every claim in the draft; "math by code, words by AI"; draft status "needs engineer approval"; the engineer approves, never the AI. Use real BRK-220 numbers, not adjectives. |
| 2 | "Our data is messy, our MES is old, IT will not allow a connection." | S03, S09, S11 | "Excel on day one" in the proof strip; staged path Excel/CSV → MES connectors (Apriso) → ERP; read-only to MES. |
| 3 | "Our data and our OEM's drawings cannot leave the plant." | S03, S08, S11 | India region, private or on-prem option, no training on your data, row-level security, read-only. Stated as plain controls, not badges. |

Runner-up objections for the FAQ: "Is this another big software project?" (start with Excel), "What does it cost?" (price set after pilots), "Who else uses it?" (honest: early access, pilots now — no names).

## 5. Competitors / references (positioning, one line each)
- **Instrumental** — "manufacturing acceleration" for electronics; sells root-cause speed with sourced metrics.
- **Augury** — agentic AI for maintenance; sells "act with your approval", grounded in plant data.
- **Sight Machine** — manufacturing data/context layer; sells "deploys in days".
- **Tulip** — composable frontline ops apps; sells start-small and connectors.
- Generic 8D/CAPA modules inside QMS suites [assumption] — forms and workflow, no evidence from MES. This is our gap: they store the 8D, we find the cause.

## 6. Current UX trends that fit (max 3)
1. **Product-as-hero with real data** (Linear, Attio). Fits: our buyer distrusts marketing art; a real NCR card with BRK-220 numbers is the proof we have instead of logos.
2. **Inline provenance / citation chips** (Hebbia, NN/g). Fits: answers objection 1 directly and is the brand idea "every answer, traced to the line".
3. **Human-approval framing for AI** (Augury, Attio). Fits: IATF culture — a named engineer signs the 8D.
Rejected: scroll-jacked storytelling that blocks reading (hurts the skim-and-leave plant head on phone); chatbot-on-landing (unasked, feels like sales).

## 7. Content model (real nouns for Zara/Leo)

**Case (canonical, from brief — use exactly):**
| Field | Value |
|---|---|
| NCR | NCR-MNS-2026-014 |
| Part | BRK-220 bracket |
| Line / station | Line 3 · ST20 press |
| Die | T-42 |
| Suspect parts | 1,246 |
| Above limit | 529 above 195 kN USL |
| Returned by customer | 14 |
| Defects start | 20 Nov, 21:55 |
| Inspector | OP29 |

**Objects on the page:** NCR (id, part, line, station, status) · KPI tile (label, value, unit) · press-force chart (time, kN, USL 195 kN line, out-of-spec points in red) · AI draft block (8D section D1–D8, sentence, citation chips, status Draft / Approved, approver) · citation chip (system · record · timestamp, e.g. "MES · ST20 press force · 20 Nov 21:55") · module (name, one-line job, loop stage) · role card (role, what they get, role statement) · FAQ item (question, 2–3 line answer) · waitlist form (email, state).

**Per-section content model (headline + subhead + proof):**
| Section | Headline job | Subhead job | Proof element |
|---|---|---|---|
| S02 Hero | Say the outcome | Name inputs (MES, past 8Ds) → output (root cause with evidence) → who decides | Live NCR card |
| S03 Proof | — | — | 4 plant facts |
| S04 Problem | Name the pain | The two worlds that never connect | Time-stamped day |
| S05 Journey | Contrast | Same steps, two outcomes | Step pairs with times/counts from BRK-220 |
| S06 8D Copilot | What it does | Seven steps, engineer last | UI fragment per step with BRK-220 data |
| S07 Loop | Why it compounds | One data layer, 7 modules | Loop diagram |
| S08 Trust | The rules | Plain controls | List of 7 principles |
| S09 Start | Low effort to start | Staged path | Source chips per stage |
| S10 Roles | Who gets what | — | Role cards |
| S11 FAQ | Objections | — | Answers |
| S12 CTA | Restate outcome | What happens after joining | Form |

## 8. Success metrics
1. 5-second test: ≥ 4 of 5 target users (quality heads/QEs) can say what the product does and who approves the 8D after 5 s on the hero.
2. Waitlist conversion: email submission rate tracked from day one; target set after 2 weeks of baseline traffic (vendor benchmarks conflict — 2–8% cold B2B is unverified, **[assumption]**).
3. Share of sign-ups from work domains (not gmail/yahoo) — quality signal for B2B.
4. Scroll reach to S06 (8D Copilot) for desktop sessions — tells us the story holds.

## 9. Risks and assumptions
- **No customers yet**: all proof is the BRK-220 case and plant facts. If BRK-220 is a demo dataset, the card must not imply a named customer. **[confirm with spec tab: is BRK-220 a real pilot or demo data?]** Copy below says "an example NCR" to stay safe.
- "IATF 16949 ready" must mean "supports IATF 8D/CAPA records", not certification. Flag for legal tone.
- "India region / private / on-prem" — confirm all three are offered at launch.
- Middle steps of the "day in the life" timeline (S04) are illustrative **[confirm with spec tab 12–15]**.
- Module-to-loop placement (S07) is my proposal **[confirm with spec]**.
- Root cause wording for BRK-220 (what changed at 21:55 — die T-42?) is **not in the brief**; draft uses the facts only and marks the cause line as placeholder.

---

## 10. Draft copy (Ruveqalabs voice: short, plain, plant words, numbers not adjectives, no hype, no exclamation marks)

### S01 Nav
- Logo · Product · How it works · Security · FAQ · **[Join the waitlist]**
- Scrolled state: same items; CTA stays visible.
- Mobile menu: same links, full-width "Join the waitlist" at the bottom.

### S02 Hero
- Eyebrow: AI quality analyst for IATF 16949 plants
- **Headline (pick one):**
  - A: **Every defect, traced to the line.** (recommended — brand idea, 5 words)
  - B: Find the root cause before the next shift.
  - C: Close the 8D with evidence, not exports.
- Subhead: Ruveqalabs reads your MES data and past 8Ds, finds the root cause with evidence, and drafts the 8D. Your engineer checks it and signs.
- Form: [ work email ] **[Join the waitlist]**
- Under form: Early access for automotive and engineering suppliers. One email, no sales calls unless you ask.
- **Live card (example NCR):**
  - Header: NCR-MNS-2026-014 · BRK-220 bracket · Line 3 · ST20 press
  - KPI tiles: **1,246** suspect parts · **529** above 195 kN · **14** returned
  - Chart title: Press force, ST20 — USL 195 kN. Marker: "First out-of-limit hit 20 Nov 21:55"
  - AI block label: Draft · D4 root cause · needs engineer approval
  - Draft text: Press force on ST20 goes above the 195 kN limit from 20 Nov 21:55. 529 of 1,246 parts in the range are above the limit. [Cause line: placeholder until spec confirms]
  - Citation chips: MES · ST20 press force · Die T-42 · Inspection · OP29 · Customer return · 14 parts
  - Button on card: Approve (disabled for viewer) / Edit

### S02-form Waitlist states
| State | Copy |
|---|---|
| Default | Placeholder: name@yourplant.com · Button: Join the waitlist |
| Focus | Helper: Use your work email so we can match you to a pilot. |
| Invalid | That does not look like an email. Check it and try again. |
| Sending | Button: Adding you… (disabled) |
| Joined | You are on the list. We will write to you when pilot places open. |
| Already joined | This email is already on the list. We will be in touch. |
| Network error | We could not reach the server. Check your connection and try again. |

### S03 Proof strip
- IATF 16949 ready · Read-only to your MES · Data stays in India · Excel on day one
- (Small label above, optional: "How we work with your plant")

### S04 Problem — a day in the life
- **Headline:** The customer calls at 8:30. The answer is in your MES.
- **Subhead:** Production data and quality decisions live in two worlds. The 8D gets written in between, by hand.
- Timeline (illustrative, [confirm with spec]):
  - 8:30 am — The OEM reports a defect. Your rating is on the line.
  - 9:00 am — An engineer exports MES data into Excel. Then another export.
  - 12:00 pm — Calls to the line, the die shop, the inspector. Who ran what, when.
  - Evening — Containment by guess: sort everything, or hope the range is right.
  - Day 3 — The 8D is written from exports and memory.
  - Six weeks later — The same defect, on another line.
- Two-worlds caption: Left: MES — press force, lots, dies, operators. Right: Quality — NCRs, 8Ds, PFMEA. "They never meet."

### S05 The defect's journey
- **Headline:** Same defect. Two ways it can go.
- **Subhead:** Follow one complaint from the first call to the signed 8D.
| Step | Today | With Ruveqalabs |
|---|---|---|
| Trace | Exports and phone calls to rebuild part history | Part genealogy from MES: line, station, die, lot |
| Contain | Sort everything, or guess the range | Suspect range from data: 1,246 parts, starting 20 Nov 21:55 |
| Compare | Gut feel on what changed | Good vs bad parts side by side: 529 above 195 kN |
| Root cause | The loudest opinion in the room | Changes and similar past cases, each with its record |
| 8D | Written from memory | Drafted with a citation on every line |
| Decide | Signed under pressure | Your engineer checks the evidence and signs |
| Learn | Lesson stays in one file | Lesson reaches every line |

### S06 Flagship — 8D Copilot
- **Headline:** 8D Copilot. From complaint to signed 8D, with the evidence attached.
- **Subhead:** Seven steps. The software does the search and the math. Your engineer makes the call.
1. **Trace the genealogy.** Every BRK-220 part back to Line 3, ST20 and die T-42.
2. **Set the containment range.** 1,246 suspect parts, from the first out-of-limit hit at 20 Nov 21:55.
3. **Compare good and bad.** 529 parts above the 195 kN limit. The rest inside it.
4. **Scan for changes.** Dies, settings, operators and shifts around the start time.
5. **Find similar cases.** Past 8Ds and NCRs with the same part, station or failure.
6. **Draft with citations.** Each sentence links to the MES record or document it came from.
7. **Engineer approves.** Nothing goes to the customer until a named engineer signs.
- Pull line: The draft is ready. You sign it.

### S07 The closed loop
- **Headline:** Fix it once. Keep it fixed.
- **Subhead:** One data layer from your MES and quality documents. Seven tools on one loop: prevent, react, learn, prevent better.
- Proposed placement [confirm with spec]:
  - Prevent: SPC Drift Early Warning — see a process drift before it makes scrap. PFMEA Gap Finder — find failure modes your PFMEA misses.
  - React: 8D/CAPA Copilot — root cause and 8D with evidence. Traceability Q&A — ask the MES in plain words. Downtime & OEE Analyzer — where the hours went, and why.
  - Learn: AI Shift Handover — what the next shift needs to know. Supplier Quality Scorecard — which supplier lots bring problems in.
- Loop caption: Every closed 8D makes the next warning earlier.

### S08 Principles / trust
- **Headline:** Rules we do not bend.
- **Subhead:** Built for plants that answer to auditors and OEMs.
- Evidence before opinion. Every claim links to the record it came from.
- Math by code, words by AI. Counts, limits and ranges are calculated, not generated.
- People decide. An engineer approves every 8D. The AI drafts, nothing more.
- Read-only. We read your MES. We never write to it.
- Your data stays yours. Row-level security per plant. No training on your data.
- Where it runs. India region, a private cloud, or on your own servers.

### S09 Start where the plant is
- **Headline:** Start with the Excel you already have.
- **Subhead:** No MES project to begin. Connect more when you are ready.
- Stage 1 — Excel and CSV. Day one. Upload exports and past 8Ds.
- Stage 2 — MES connectors. Apriso first. Read-only.
- Stage 3 — ERP. Lots, suppliers and returns in the same view.

### S10 Value per role (role statements, not customer quotes — label: "What each role gets")
| Role | What they get | What they'd say |
|---|---|---|
| Quality engineer | Genealogy, range and draft in one place | "I check the evidence instead of building it." |
| Quality head | 8Ds the OEM and auditor can follow | "Every line in the 8D points to a record." |
| Supervisor | Clear shift handover and containment list | "I know which parts to hold before the shift starts." |
| Maintenance | Downtime causes tied to the machine | "I see which press, which die, which hour." |
| Plant head | Fewer repeat complaints, rating protected | "The same defect does not come back." |
| Owner | Protection of the OEM rating | "We keep the customer." |
- Small note under cards: Role statements describe the intended use. We are in early access and do not quote customers yet.

### S11 FAQ — "Questions plants ask before they start"
1. **Will the AI decide the root cause?** No. It finds the evidence and drafts. An engineer reviews every line and signs. Counts and limits are calculated by code.
2. **Can an auditor follow an AI-drafted 8D?** Each sentence links to the MES record or document it came from, so the auditor sees the same evidence the engineer saw.
3. **Does our data leave India?** It does not have to. Choose the India region, a private cloud, or your own servers.
4. **Do you train AI models on our data?** No.
5. **Will it change anything in our MES?** No. Access is read-only.
6. **Our MES is old. Can we still use it?** Yes. Start with Excel or CSV exports on day one. Connectors (Apriso first) come later.
7. **Who is it for?** Automotive and engineering suppliers working to IATF 16949, from about 200 to 2,000 people.
8. **What does it cost?** Prices are set after the first pilots. Join the waitlist and we will share them with you first.
9. **What happens after I join?** We write to you when pilot places open, and set up a first look with your own data.

### S12 Final CTA + footer
- **Headline:** Solve every defect once.
- **Subhead:** Join the waitlist for early access. We start with your Excel exports.
- Form: same as hero (all 7 states).
- Footer: Logo · Product · How it works · Security · FAQ · Privacy · Terms · © 2026 Ruveqalabs. Line: Every answer, traced to the line.
