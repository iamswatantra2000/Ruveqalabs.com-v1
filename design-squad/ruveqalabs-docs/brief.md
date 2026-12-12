# Brief: Ruveqalabs — Docs tab and Learn section

**Figma file:** https://www.figma.com/design/XTW1yitlTpAoDUQXqKsReg (pages prefixed "📚 Docs ·")
**Date:** 2026-12-06
**Content partner:** Tara (docs director). Content source: `frontend/content/docs/`.

## His thoughts (as written)
> its time to build the screens for docs section / learn section for our application. based on your reaseach and all. sit with /figma-design-squad:figma-design-squad and finalizing all the screens in figma for docs section of our application.

## What we understood
- "finalising all the screens" → every page type in Tara's plan, every interactive component in `components.md`, with every state, ready for the Dev Squad.
- "based on your research" → the screens carry the real content already written (8D method, genealogy lesson, quick-start, glossary), not placeholder text.
- Feeling words → design words: **a calm reference you can learn from** — reading-first, generous measure (~68 ch), quiet chrome, interactive parts that feel like product UI (Signal), not a game.

## Product
- What it is: the Docs tab of Ruveqalabs (`/docs`). Two jobs: (1) learn the product (one section per sub-application), (2) learn quality and MES in depth (Learn track + Academy).
- Platform: web. Main frame **1440×900 laptop, dark** (Signal default for workspace), light by switching variable mode. **Floor tablet 1024×768** for the lesson page (48 px targets, +2 px type). **No phone layouts** (phones are not allowed on site).
- Primary users: quality engineers (learn the product fast), supervisors / quality heads (overviews), plant admins (setup), evaluators (decide before they have an account).
- Main job: "Help me understand X well enough to do it at my plant today."

## Scope — screens
| id | Screen | Content used |
|---|---|---|
| D01 | Docs home | sections by group (Start here / Using Ruveqalabs today / Planned / Look things up), Learn track card, continue where you left off, search |
| D02 | Learn track overview | modules and lessons (orders 1–9+), time, progress per lesson, quiz scores |
| D03 | Lesson page — The 8D method | `learn/8d-method.mdx`: goal line, Term hover, Diagram `8d-steps` with Part panel, callouts, table, RoleTabs, on-this-page TOC |
| D04 | Lesson page — Genealogy and traceability | `learn/genealogy-and-traceability.mdx`: Diagram `genealogy-trace`, Playground `suspect-range`, TryIt, Quiz |
| D05 | Quiz flow | question → checked right → checked wrong + retry → end screen (score, "You passed", next lesson) |
| D06 | Tutorial — Quick start | `get-started/quick-start.mdx`: Steps with Done ticks and progress bar, TryIt, Next |
| D07 | Explanation — What is Ruveqalabs | Diagram `ncr-lifecycle`, sub-products table, RoleTabs |
| D08 | Glossary | A–Z index, filter, entries with anchors |
| D09 | Docs search (⌘K overlay) | results grouped by section, keyboard hints, no results state |
| D10 | Planned module page | one overview, "Planned" status, what it will do, no screens |
| D11 | Academy progress (P2) | paths, lessons done, scores, badge |
| D12 | Ask the docs (P2, AI) | answer with citations to pages, "the docs don't cover this" state |
| D13 | Lesson on floor tablet 1024 | D04 in floor density |
| D14 | 404 / page not found + offline/error | |

Components (on 🧩 Components): docs shell (top bar, left nav, TOC), page header, callouts (Note, Tip, Warning, AI), Term popover, Quiz (all states), Steps, TryIt (+ recording fallback), RoleTabs, Diagram frame + Part panel, diagrams `8d-steps`, `fishbone`, `genealogy-trace`, `isa95-levels`, `ncr-lifecycle`; Playgrounds `suspect-range`, `problem-statement`, `five-why`, `oee`, `cpk`, `control-chart-rules`; Feedback (yes / no / comment / thanks), Next, Breadcrumbs, prev/next pager.

- Added by squad: search overlay, 404, loading skeleton, "progress saved in this browser" note, signed-in vs visitor top bar.
- Out of scope: phone sizes, marketing site, the app's NCR screens themselves.

## Look and feel
- Signal (design-system/signal), Cobalt brand A. Dark default; light via variable mode. Iris only on AI (the `[!AI]` callout, Ask the docs). Status colours only for right/wrong and status. No decorative gradients in the docs (reading surface).
- Type: Inter for UI and body (16/26 for reading text — long-form exception to Signal's 14/20, proposed), mono for IDs, Signal title ramp for headings.

## Assumptions
- Docs are public (visitors) with the same shell when signed in; the top bar shows "Sign in" for visitors, the avatar for users. (Open question in Tara's plan.)
- Docs get their own shell (top bar + left section nav + right TOC), not the app's 232 px rail, so evaluators can read without an account.
- Figma: new pages in the existing Ruveqalabs Figma file (reuses the Signal variables already set up there), prefixed `Docs ·`.

## Definition of Done
- [ ] Best-Of Board (inspiration.md) with a steal list for every screen
- [ ] D01–D14 hi-fi at 1440 dark (D13 at 1024), with states; light checked by mode switch
- [ ] Every component in components.md built with variants and states
- [ ] Clickable prototype: home → Learn track → lesson → diagram parts → quiz → next lesson; search; tutorial steps; glossary term hover
- [ ] Every rubric item ≥ 4 or listed as a known limitation
- [ ] Handoff: file link, prototype links, decisions, retro

## Canonical learner state (added 2026-12-07)
10 lessons: M1 1–3 Coming soon; M2 4 8D method, 5 Describe a problem, 6 5-Why and fishbone, 7 Linked is not caused; M3 8 What an MES is, 9 Genealogy and traceability, 10 Serialised and lot-based production (Coming soon). Done 4 (5/5), 5, 6, 8 (4/4); 7 not started; 9 in progress; Continue → Lesson 9. Quick start 2 of 6. Quiz sizes: what-is 2, quick-start 3, 8D method 5, lessons 5–9 4.
