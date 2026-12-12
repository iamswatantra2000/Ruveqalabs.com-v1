# Research: Ruveqalabs Docs tab and Learn section

Author: Maya (UX strategist) · 2026-12-06 · Sources: brief.md, `frontend/content/docs/`
(README, components.md, 9 pages), hunt-maya.md. Facts not from a source are marked *(assumption)*.

## 1. Problem statement
A quality engineer needs to understand a product task or a quality method (8D, traceability,
5-Why) well enough to use it at their plant **today**, because an open defect or a customer
deadline is waiting, but today that knowledge is spread across PDFs, consultants and
tribal memory, and product help rarely teaches the domain behind the buttons.

## 2. Users (four roles, from Tara's `audience` field)

| Role | Goal in the docs | Context of use | Frustration | Tech comfort |
|---|---|---|---|---|
| **Quality engineer (QE)**, primary | Learn the product fast and run a correct 8D | Laptop at desk between floor walks; sometimes floor tablet; 5–15 min windows | Generic help that explains buttons, not "what does good D2 look like" | Medium–high |
| **Quality head / supervisor** | Overview: what Ruveqalabs does, what the team is learning, how to coach | Laptop, meetings, preparing customer reviews | Long pages when they need the one-screen picture | Medium |
| **Plant admin** | Set up plant, users, imports correctly once | Laptop, setup week, step-by-step | Missing prerequisites; not knowing what's planned vs live | High |
| **Evaluator** (no account) | Decide if Ruveqalabs fits, before talking to sales | Laptop, comparing vendors, sceptical | Sign-up walls; marketing words instead of real screens | Medium–high |

## 3. Top 3 jobs per user (JTBD)

**Quality engineer**
1. When a defect lands and I must start an 8D, I want to see what each discipline asks for, so I can write a D2 and containment my customer accepts.
2. When I'm new to Ruveqalabs, I want to walk one real-looking defect end to end in a demo, so I can trust the tool before using it on a live NCR.
3. When I meet a term (Cpk, genealogy, ISA-95), I want its meaning without leaving the page, so I keep my place.

**Quality head / supervisor**
1. When I'm asked "what is Ruveqalabs", I want a one-page picture (lifecycle + modules), so I can explain it to my team and plant manager.
2. When I onboard a new engineer, I want a numbered Learn track with times and quiz scores, so I can assign "lessons 1–4 by Friday" and see they've done them *(score visibility for heads is an assumption; P2 Academy)*.
3. When I review an 8D, I want the role view of a page (RoleTabs: Quality head), so I know what to check, not how to type it.

**Plant admin**
1. When I set up the plant, I want tick-off steps with prerequisites, so I don't miss a step and redo imports.
2. When a module is labelled "Planned", I want an honest one-page "what it will do", so I can plan without chasing sales.
3. When something fails, I want to search an error or label and land on the right how-to, so I fix it without a ticket.

**Evaluator**
1. When I'm comparing vendors, I want to understand the product in 5 minutes without signing up, so I can shortlist it.
2. When a claim sounds big ("AI finds the root cause"), I want to see exactly what the AI does and what the engineer decides (the `[!AI]` callout), so I can judge the risk.
3. When I want proof, I want to try it on fake data (TryIt / demo plant), so I see real screens, not slides.

## 4. Top 3 user problems, ranked (drive Arjun's flows)
1. **"Where do I start?"**: two jobs (learn the product / learn the domain) and four roles share one home. Home must route by need in 5 seconds. → D01, D02.
2. **"I need to do this today, not study it"**: every page must state its goal and time up front, and the interactive parts (Steps, TryIt, Playground) must shorten the path to doing. → D03, D04, D06.
3. **"Can I trust it?"**: right/wrong feedback that explains, honest Planned labels, cited AI answers, "the docs don't cover this". → D05, D10, D12, D14.

## 5. Competitors / reference positioning
- **Stripe Docs**: task-first developer docs; outcomes before product names.
- **Next.js Learn**: free course with chapters and progress tied to an account.
- **Supabase Docs**: product docs with ⌘K + Ask AI in the top bar and card-grid home.
- **Brilliant**: interactive lessons where feedback teaches; consumer, gamified.
- **ASQ / consultant 8D training** *(assumption, not hunted)*: paid, slide-based, disconnected from tools; the gap we fill.

## 6. UX trends that fit (2025–2026)
1. **Ask-the-docs with citations and admitted gaps** (Kapa, Mintlify, Supabase). Fits because our product's own AI rule is "cited, never guessing"; the docs should prove it. Iris only.
2. **Interactive docs (do, not read)**: Steps with ticks, sandboxes, live calculators. Fits because QEs learn by running the 8D on a defect; the demo plant and Playgrounds are the product's best argument.
3. **Docs readable by agents** (Stripe offers pages to the CLI/agents). Fits our MDX-first, readable-without-JS rule; low design cost (a "Copy as Markdown" item in the page menu). *Optional, P2.*
Rejected: gamification (streaks, XP, mascots). It breaks "calm reference, not a game". Floating chat bubbles on reading pages: noise.

## 7. Content model (page types and their parts)
All pages share: `title`, `description` (≤160 ch), `type`, `audience[]`, `section`, `order`, `updated`, `status`; shell = top bar, left nav (13 sections in 4 groups), breadcrumbs, right TOC, Feedback, prev/next pager.

| Type | Example (real) | Parts |
|---|---|---|
| **Lesson** | "The 8D method, D0 to D8" · 10 min · order 4 | header (type label, time, goal line), Term hovers, Diagram + Part panel, ≤3 callouts, table, RoleTabs, Playground, TryIt, Quiz (3–5 Qs, pass ≥80%), Next, Further reading |
| **Tutorial** | "Quick start: your first 8D with the demo plant" · 15 min | header, prerequisites, Steps (`id`, step titles, Done ticks, "n of N done", Start over), TryIt (or recording fallback), Quiz optional, Next |
| **How-to** | "Raise an NCR" (planned) | header, Steps, UI labels in bold, TryIt, related links |
| **Explanation** | "What is Ruveqalabs" · 4 min | header, Diagram `ncr-lifecycle`, sub-products table, RoleTabs, `[!AI]` callout |
| **Reference** | Glossary (23 entries) | filter, A–Z, `Entry` (id, term with acronym expanded, definition, anchor) |
| **Planned overview** | one per sub-app | status pill "Planned", what it will do, who it's for, no screens |
| **Release note** | What's new | date, items |
| **Track / progress** (D02, D11) | Learn track: orders 4–9 seen (5-Why 6, linked-not-caused 7, MES 8, genealogy 9) | module, lesson number, title, time, state (not started / in progress / done), quiz score |
| **Search result** (D09) | | title, section, matched description snippet, type label |
| **AI answer** (D12) | | question, answer, citations (page title + section + anchor), "docs don't cover this", feedback |

Realistic data: demo plant "Demo Brackets (fake)", Plant 1 · Line 3, station ST20, NCR `NCR-MNS-2026-014`, die change event, serial numbers in mono.

## 8. Success metrics
1. **Time to first value**: an evaluator or QE reaches the first lesson or Quick start from D01 in ≤ 2 clicks and ≤ 10 s *(target, assumption)*.
2. **Tutorial completion**: ≥ 60% of people who tick step 1 of Quick start tick the last step *(target, assumption)*; measured with the anonymous component events.
3. **Learning**: first-attempt quiz pass rate (≥80%) per lesson; a lesson under 50% is flagged for rewrite.
4. **Self-service**: "Was this helpful?" Yes ≥ 75%, and the Ask-the-docs "not covered" rate trending down month on month (each one is a content gap ticket).

## 9. Risks and assumptions
- Docs are public and share one shell for visitors and users (brief assumption; open in Tara's plan).
- Public demo sandbox doesn't exist yet → TryIt must have a designed recording/screenshot fallback state, not a broken button.
- Browser-stored progress can vanish (private mode, blocked storage) → design a calm "progress couldn't be saved" note.
- Planned modules risk reading as vapourware → show what's live first; Planned is a clearly labelled group, last before Reference.
- Floor-tablet use of lessons (D13) is assumed for QEs on the floor; confirm with a plant visit.
- Ask the docs (D12) and Academy (D11) are P2; design them, but nothing on P1 screens should depend on them.
