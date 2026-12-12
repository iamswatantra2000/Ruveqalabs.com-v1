# Best-Of Board — Docs tab

Merged from hunt-maya.md, hunt-arjun.md, hunt-leo.md, hunt-zara.md (all refs ≥ 18/25).
Patterns only; nothing is copied. Everything is restyled in Signal.

## Visual direction (chosen): A "Field Manual"
Calm and exact. One 720 px reading column, hairlines instead of shadows, body 16/26 in
`fg-secondary` with headings in `fg-primary`, mono only for IDs and codes. Borrowed from B
"Lab Notebook": lessons put the diagram or playground first and the text after. Borrowed from C
"Blueprint": numbered figure captions, dot grid only inside diagram frames.
Why: matches "a calm reference you can learn from"; B risks a game feel, C puts noise behind text.

## Steal list

| Screen | Patterns combined (source) | Why |
|---|---|---|
| Shell (all) | sticky grouped left nav as disclosure buttons, not a tree (Supabase, APG disclosure nav) + right "On this page" with scroll-spy, H2/H3 only (NN/g) + top bar with ⌘K field, **Ask the docs** (Iris), Sign in (Supabase) | familiar docs shell; evaluators read without an account |
| D01 Home | jobs first: "Run your first 8D", "Learn the 8D method", "Trace a suspect lot", "Set up your plant" (Stripe) + the four nav groups as a browse grid with one-line descriptions, Planned shown with a pill (Stripe, Supabase) + "Continue where you left off" card (Next.js Learn) | route by need, then browse |
| D02 Learn track | module path with filled nodes (Brilliant) + one "Continue: Lesson 5 · 10 min" primary + Next up block + "Progress saved in this browser. Sign in to keep it on any device." (Next.js Learn, improved) + numbered lessons (Linear Method) | progress without sign-in |
| D03/D04 Lesson | goal + type + time header (Diátaxis) + diagram/playground as captioned figures in the text flow (Comeau, Blueprint) + Part panel beside the diagram (Brilliant) + four callouts, only Warning and AI coloured (Mintlify, re-ruled) + Term popover from the word with a safe area (Emil Kowalski, Linear) + RoleTabs automatic activation, remembered (APG) | learn by doing, read after |
| D04 suspect-range | two-thumb slider on a timeline with live counts and a warning naming the uncaught serial (APG multi-thumb, Brilliant feedback) | feedback while reasoning is fresh |
| D05 Quiz | radio group + separate **Check** (APG) + icon + word + why on right and wrong, focus moves to result, **Try again** on wrong only (Brilliant) + end screen: score, "You passed", next lesson | explains, never punishes |
| D06 Tutorial | vertical numbered timeline, markers turn into ticks, sticky "2 of 6 done", Start over link (Mintlify Steps, GOV.UK step by step) + TryIt as a product button with "Demo plant — fake data" (Stripe) | tick off while doing |
| D07 Explanation | essay column, no chrome inside (Linear Method) + ncr-lifecycle diagram figure | reads like a briefing |
| D08 Glossary | filter + A–Z jump bar + heading-with-anchor entries + "Used in" back-links (MDN, ours) | one page, 23 entries |
| D09 Search | combobox, focus stays in input, ↑↓ highlight instant, grouped results, one-line snippet, keycap footer (Algolia DocSearch, APG, Raycast, Linear) + last row "Ask the docs about '…'" (Kapa) | one keyboard entry |
| D10 Planned | essay page + "Planned" pill + what it will do + what exists today (Stripe status label) | honest about scope |
| D11 Academy | paths with filled nodes, lessons done, best score, completion badge (Supabase Learn, Brilliant) | P2 |
| D12 Ask the docs | answer with numbered citations → page cards, "The docs don't cover this yet" + "Tell us what you needed" (Kapa) in Iris | cited, never guessing |
| D13 Floor tablet | Signal floor density on **Light** theme: 18/28 body, 48 px targets, nav as drawer, TOC as disclosure under header (NN/g, Leo) | glare, gloves |
| D14 404 / offline | say what happened, search field, links to Home and Learn (NN/g error pages) | always a next step |

## Motion (motion-spec.md is the source)
- In-page: Smart Animate 180 ms ease-out; page to page: Dissolve 120 ms.
- Popovers grow from their trigger 0.96 → 1 + fade (Emil Kowalski); ⌘K fades + scales from 0.95 (Linear).
- Selection highlight, TOC indicator, Steps tick: instant or 120 ms (Vercel guidelines).
- Lesson complete: a quiet check, score and progress fill (~600 ms total). No confetti, shake or bounce.
- AI answer streams at 30 ms a word, max 1.2 s. Reduced motion: 120 ms fades only.

## Avoid list
Streaks, XP, mascots, confetti (Duolingo/Brilliant game layer) · floating chat bubbles · colour per callout type · tree-widget nav · 96 px editorial headlines on docs · scroll fade-ups on body text · heavy 3-line search snippets · progress that requires sign-in · a marketing-style home that scrolls 8 sections.
