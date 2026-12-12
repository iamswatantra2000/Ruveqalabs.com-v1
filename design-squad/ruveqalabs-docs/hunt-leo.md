# ② HUNT — Leo (Visual Lead): next-level visuals for docs and lessons

Lens: premium, dark-first long-form technical docs and learning pages (2025–2026), inside Signal: reading measure and type scale, heading rhythm, code/ID styling, callouts, tables, thin-line diagrams with selectable parts, lesson headers, course cards, quiz cards.

**Method note.** 11 lookups (8 web searches + 3 page fetches; WebSearch/WebFetch only, no browser, no Figma). WebFetch returns text, not pixels. Measurements below come from published design docs (Vercel `design.md`), a third-party teardown (Linear Method), research summaries (Baymard line length) and the products' own descriptions (Brilliant, Supabase Learn, Mintlify). Where I describe colour or density from memory of the live sites, I say so. **Before BUILD, someone should screenshot the top 3 (Vercel docs, Linear Method, Stripe docs) at 1440 dark** to confirm.

Scores: Fit / Clarity / Craft / Freshness / Feasibility, 1–5 each. Keep threshold 18/25.

---

## References (9 kept, all ≥ 18)

### 1. Vercel — Geist design language (`design.md`) and docs   score 23/25 (F5 C5 Cr5 Fr4 Fe4)
URL: https://vercel.com/design.md · https://vercel.com/docs
What's great: The most explicit published rules for a reading surface. Prose runs 60–68 characters and spans 6–7 of 12 columns, while tables, charts and diagrams may use all 12. Leading tightens as type grows (body ≈ 1.5, headings 1.2–1.3). Mono is only for code, paths and identifiers, and only the identifier goes mono, not the sentence around it. Shadows are banned; hairlines (1 px) and space separate things. Numeric table columns right-align, headers included. Spacing gaps are tiered: inside a group 8–16, between groups 24–32, sections 32–48, 64 for chapter breaks.
Use it for: D03/D04/D06/D07 measure (prose 672 inside a 720 content column, wide blocks break out); heading rhythm (h2 48 above / 12 below); tables in D03, D07, D08; mono IDs inline (`NCR-MNS-2026-014`).
Avoid from it: Geist faces and its pure black/white neutrals; ours are Inter + warm graphite. Its anti-badge stance is too strict for us: status chips are required.

### 2. Linear — The Method / docs   score 21/25 (F4 C5 Cr5 Fr4 Fe3)
URL: https://linear.app/method (teardown: https://webtrends.pages.dev/posts/linears-method-page-teardown)
What's great: A single fixed reading column (~720 px) with almost no imagery; body Inter at 18/1.6; off-white text rather than pure white on near-black (also noted in dark-mode guides). The page reads like an essay: hierarchy from size, weight and space alone.
Use it for: D07 "What is Ruveqalabs" and D10 Planned module (essay pages, no chrome inside the column); the choice to set body in `fg-secondary` (11.9:1) and lift only headings and bold to `fg-primary` to cut halation.
Avoid from it: Scroll-driven fade-ups on body copy (text at partial opacity is hard to read) and the 96 px editorial headline; a docs h1 stays at Signal `display` 32/40.

### 3. Stripe — docs   score 21/25 (F4 C5 Cr5 Fr3 Fe4)
URL: https://docs.stripe.com (how it's built: https://stripe.com/blog/markdoc)
What's great: The benchmark three-column shell: sticky section nav, readable centre, right column for context. Interactive pieces are built from the product's own component library, so the docs feel like the product. Prompt characters (`$`) are not selectable, so copying is safe. Content components let readers try the product without leaving the page.
Use it for: The D01–D10 shell (nav 264 / content 720 / TOC 224); TryIt (D04, D06) styled as a product button with a "Demo plant — fake data" banner; Steps (D06); code/query blocks with copy and unselectable prompts.
Avoid from it: The two-column "explanation + code" API layout (we have little code) and the language switcher.

### 4. Brilliant — lesson design   score 20/25 (F4 C4 Cr5 Fr4 Fe3)
URL: https://brilliant.org/resources/choosing-brilliant/how-brilliant-teaches-math/
What's great: Concept first through a diagram or manipulable model, symbols later. Short lessons (about 5 interactive problems plus a skill check). Feedback lands while reasoning is fresh, and a wrong answer is a retry, not a punishment. Clear level → lesson structure with visible progress.
Use it for: D04 (Diagram `genealogy-trace` and Playground `suspect-range` before the explanation text that uses them); D05 quiz states (wrong = "Not quite" + why + Retry, never a red wall); D02 module/lesson structure with time and score per lesson.
Avoid from it: The bright, playful game palette, mascots, streaks and celebration bursts. Brief says "not a game"; we stay in Signal.

### 5. Supabase — docs and Learn app   score 19/25 (F4 C4 Cr4 Fr4 Fe3)
URL: https://supabase.com/blog/new-supabase-docs-built-with-nextjs · Learn app README (mirror of `apps/learn`)
What's great: Everything in one sidebar so readers see all products without drilling; a separate Learn surface with courses, chapter counts and chapter progress indicators, command-menu search, dark/light switching. Near-black ground with one brand accent (from memory of the live site).
Use it for: D01 grouped single sidebar (Start here / Using Ruveqalabs today / Planned / Look things up); D02 and D11 chapter progress per lesson; D09 ⌘K search.
Avoid from it: Its green accent and the habit of putting many small icons in the nav.

### 6. Mintlify — callout system (the engine behind many 2025–26 docs incl. AI-company docs)   score 21/25 (F4 C5 Cr4 Fr3 Fe5)
URL: https://www.mintlify.com/docs/components/callouts
What's great: A small, fixed callout set (Note, Info, Tip, Warning, Check, Danger) each with a preset icon; guidance that "Check" confirms a completed task while the others guide before acting. Shows how far a tight set goes.
Use it for: Our four callouts on D03/D04/D06/D07: Note (neutral), Tip (neutral + `accent-fg` icon), Warning (`warning-*` + `triangle-alert` + word), AI (`ai-*` + "AI" chip). Steps "Done" (D06) plays the Check role.
Avoid from it: Colour per callout type. In Signal, Note and Tip are not statuses, so they stay neutral; only Warning and AI carry colour.

### 7. Raycast — manual   score 18/25 (F2 C4 Cr5 Fr3 Fe4)
URL: https://manual.raycast.com
What's great: Dark-native, tight surface ladder (near-black canvas, surfaces stepping up by a few % lightness, from third-party extraction), keyboard hints shown as keycaps everywhere, crisp command-palette search.
Use it for: D09 search overlay (grouped results, `↑↓ ↵ esc` keycap hints in `bg-sunken` + `border-default`, mono); keyboard hints in D05 quiz (1–4 to pick, ↵ to check).
Avoid from it: Theme-studio colour play and screenshot-heavy pages. (Fit is low because it is a launcher manual, not learning content; we take only search and keycaps.)

### 8. Josh Comeau / course-platform pattern (also Emil Kowalski's platform)   score 18/25 (F3 C4 Cr5 Fr4 Fe2)
URL: https://www.joshwcomeau.com/courses/ · https://emilkowal.ski/ui/how-i-built-my-course-platform
What's great: Custom widgets embedded inside lesson prose, same stack as the reading page, so an interactive sits in the text flow like a figure, with a caption. Mixed modes (read, play, check) inside one page.
Use it for: Diagram frame and Playground as "figures" with a caption line (`type/docs/caption`) in D03/D04; Part panel as an in-frame explanation, not a modal.
Avoid from it: Whimsy (bouncy motion, illustrated characters, hand-drawn type). Feasibility is low for bespoke widgets; we limit to the 5 diagrams and 6 playgrounds already specified.

### 9. Line-length and dark-mode reading research (Baymard + dark-mode typography notes)   score 20/25 (F5 C4 Cr3 Fr3 Fe5)
URL: https://baymard.com/research-articles/line-length-readability · https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/typography
What's great: Optimal body line length 50–75 characters; ~1.5–1.7 line height at 16 px, and more leading in dark mode because light-on-dark strokes read heavier; avoid very thin weights in dark mode.
Use it for: The reading ramp: body 16/26 (1.625), lead 18/28, measure 68ch (= 672 px), weight never below 400, floor body 18/28 at 500.
Avoid from it: n/a (principles, not a look).

Dropped: generic "dark-mode website examples" listicles and template galleries (fail Craft and Feasibility); unofficial "DESIGN.md" re-extractions (used only to sanity-check, never cited as fact).

---

## What the hunt says, in one paragraph
The best 2026 docs are quiet: one reading column of ~68 characters, hairlines not shadows, mono only for the identifier, a tight fixed set of callouts, and interactive pieces that look like the product's own UI (Stripe) placed in the text like figures (Comeau), teaching concept-first with forgiving feedback (Brilliant). None of them needs colour to make hierarchy.

## Screen map (best reference per screen)
| Screen | Primary refs | What we take |
|---|---|---|
| D01 Docs home | Supabase 5, Stripe 3, Vercel 1 | One grouped sidebar; 3-col card grid of sections; "Continue where you left off" card first; ⌘K field in top bar |
| D02 Learn track overview | Brilliant 4, Supabase 5 | Module → lesson list, time and score per lesson, progress track, Done = success icon + word |
| D03 Lesson — 8D method | Vercel 1, Linear 2, Mintlify 6, Comeau 8 | Measure, heading rhythm, callouts, `8d-steps` as a captioned figure with Part panel, RoleTabs as Signal tabs |
| D04 Lesson — Genealogy | Brilliant 4, Comeau 8, Stripe 3 | Diagram and Playground before the prose that explains them; TryIt as product button; wide breakout 1008 |
| D05 Quiz flow | Brilliant 4, Raycast 7 | One question per card; Not quite + why + Retry; keyboard hints; end score in Funnel Display |
| D06 Tutorial — Quick start | Stripe 3, Mintlify 6 | Steps with Done boxes and "2 of 6 done" track; TryIt; Next |
| D07 What is Ruveqalabs | Linear 2, Vercel 1 | Essay page; `ncr-lifecycle` diagram full content width; sub-products table |
| D08 Glossary | Vercel 1, Stripe 3 | A–Z sticky index, anchors on h3 terms, filter field |
| D09 ⌘K search | Raycast 7, Supabase 5 | Grouped results, keycap hints, no-results state with "Ask the docs" (AI, Iris) |
| D10 Planned module | Linear 2 | Essay layout, "Planned" chip (neutral, `circle-dashed`), no screenshots |
| D11 Academy progress | Brilliant 4, Supabase 5 | Path cards with progress and scores; badge as a quiet mark, not a trophy |
| D12 Ask the docs (AI) | Mintlify 6 (AI callout logic) | Whole answer surface in `ai-*`; citations as Signal citation chips to pages; "The docs don't cover this" state |
| D13 Floor tablet 1024 | Baymard 9 + Signal floor theme | +2 px type, 48 px targets, nav drawer, TOC as select, Part panel below diagram |
| D14 404 / offline | Linear 2 | Plain essay-style message, search field, links to Start here |

---

## Visual directions (all inside Signal; none invents colour or faces)

### A. "Field Manual"  — recommended
- Mood: calm, exact, trustworthy. Fits engineers who read specs and want a reference, not a show.
- Palette: Signal dark as is. Reading text `fg-secondary` #CAC7C3 on `bg-canvas` #0A0806 (11.9:1); headings/bold `fg-primary` #FDFAF6 (19.2:1); meta `fg-muted` #A4A19D (7.8:1); links `accent-fg` #A7C4FE (11.4:1). Accent cobalt only for links, active nav/TOC, selection in diagrams, progress fill, the one primary button. Warning and right/wrong in status colours with icon + word. Iris only in the AI callout, Ask the docs and AI search.
- Type: Funnel Display on the Signal title ramp (32 / 24 / 20 / 16) for headings; Inter 16/26 body, 18/28 lead, 14/22 small, 13/20 caption; IBM Plex Mono 14 for inline IDs and code.
- Shape: radius 12 cards/callouts/diagram frames, 8 nodes/options, 4 inline code; 1 px hairlines; no shadows except overlays (search, Term popover); separation by tone (`bg-canvas` → `bg-surface` → `bg-raised`).
- Diagrams: thin-line technical drawings, 1.5 px connectors in `border-control` (3.6:1; `border-strong` is only 1.7:1 and fails 3:1 for meaning), nodes on `bg-canvas` inside a `bg-surface` frame with a 24 px dot grid at 4 % opacity; selected part = 2 px cobalt outline + `accent-subtle` fill, others dim to 45 %.
- Iconography: Signal Lucide set, 1.5 stroke. Missing for docs: `book-open`, `lightbulb`, `graduation-cap` — add to the set first if used (Signal rule).
- Built from: Vercel 1 (measure, hairlines, mono-for-ID), Linear 2 (one quiet column, off-white text), Stripe 3 (product-UI components in docs).

### B. "Lab Notebook"
- Mood: hands-on, curious, guided. For first-time learners in the Learn track.
- Same palette, but lessons lean on wide figures: every concept opens with a 1008-wide diagram or playground, prose follows in shorter blocks; progress rail fixed at the left of the content column; quiz cards larger (32 px padding, 56 px options).
- Built from: Brilliant 4 (concept first, forgiving feedback), Comeau 8 (widgets as figures).
- Risk: pushes toward "game", fights the "calm reference" feeling, and makes reference pages (glossary, explanations) feel heavy.

### C. "Blueprint"
- Mood: technical, drafted, engineered. Echoes the landing's engineering grid.
- Same palette, plus the 24 px engineering grid visible behind the whole page at 4 %, numbered figures ("Fig 2.1"), mono section indices in eyebrows.
- Built from: Vercel 1 (grid), the landing's own grid language.
- Risk: a page-wide grid behind 16 px reading text adds noise on the reading surface, against "no decoration on the reading surface"; at floor contrast it would have to disappear anyway.

### Recommendation: A "Field Manual", borrowing two things from B and C
"A calm reference you can learn from" is A word for word: quiet chrome, a 68ch column, colour only where it means something. From B we take the lesson rhythm (diagram or playground first, then the text, forgiving quiz feedback) for D03–D05 only. From C we take numbered figure captions ("Figure 1 · The eight disciplines") and the dot grid only inside diagram frames, never behind text. This keeps one look across reference pages and lessons, and every piece is buildable with Signal tokens as they are.

---

## Key visual decisions for the board (with why)
1. **Body in `fg-secondary`, headings in `fg-primary`.** 11.9:1 is still AAA, it cuts halation on long dark reads, and it gives hierarchy without size jumps.
2. **Headings reuse the Signal title ramp; only reading sizes are new** (16/26, 18/28, 14/22, 13/20, mono 14/22). Keeps one type system.
3. **Prose 672 (68ch) inside a 720 content column; wide blocks 1008.** Matches the brief's ~68 ch and Vercel's 6–7 of 12 columns; diagrams with a Part panel need more than 720.
4. **Note and Tip callouts are neutral; only Warning and AI carry colour.** Status is sacred; Iris is AI only.
5. **Diagram lines use `border-control`, not `border-strong`.** Meaning-carrying graphics need 3:1; `border-strong` is 1.7:1 in dark.
6. **D13 uses Signal's `floor` theme, which is light-polarity.** Signal says the floor is light (glare); the brief's "D04 in floor density" should therefore be light ground + 18/28 body + 48 px targets, not dark with bigger type. **Director to confirm.**
7. **Docs top bar 56, not the app's 52.** It carries tabs + a 320 px search field; 52 is tuned for the app bar.
8. **One primary button per view still holds:** while a quiz is in view, Check is the primary; TryIt and Next are secondary until the quiz is done, then Next lesson becomes primary.

## Tokens
`tokens.json` in this folder = landing tokens (colours, primitives, spacing, radius, size, border, opacity, effects, product motion), plus a resolved `floor` column for every semantic colour, plus the docs extension: `type/docs/*` (h1–h4 aliases, lead, body, small, caption, eyebrow, nav, toc, table-head, code-inline, code, id, quiz-option, diagram-label, stat), `layout/docs/*` (topbar 56, nav 264, content 720, prose 672, TOC 224, wide 1008, part panel 288, gap 64), `density/desk` and `density/floor` (+2 px type, 48 px targets, nav drawer, TOC as select), and `docs/*` component recipes (callout, diagram, lesson header, course card, quiz, table). Marketing type, section spacing and the accent wash are dropped: landing only.

Sources: [Vercel design.md](https://vercel.com/design.md) · [Linear Method teardown](https://webtrends.pages.dev/posts/linears-method-page-teardown) · [Stripe Markdoc](https://stripe.com/blog/markdoc) · [Brilliant: how we teach](https://brilliant.org/resources/choosing-brilliant/how-brilliant-teaches-math/) · [Supabase docs rebuild](https://supabase.com/blog/new-supabase-docs-built-with-nextjs) · [Mintlify callouts](https://www.mintlify.com/docs/components/callouts) · [Raycast manual](https://manual.raycast.com) · [Josh Comeau courses](https://www.joshwcomeau.com/courses/) · [Emil Kowalski course platform](https://emilkowal.ski/ui/how-i-built-my-course-platform) · [Baymard line length](https://baymard.com/research-articles/line-length-readability) · [Chrome typography guidance](https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/typography)
