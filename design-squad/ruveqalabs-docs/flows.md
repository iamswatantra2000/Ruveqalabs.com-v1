# Flows — Ruveqalabs Docs tab and Learn section

Author: Arjun (UX Architect). Inputs: `brief.md`, `hunt-arjun.md`, content in
`frontend/content/docs/` (README.md nav order, components.md behaviour, the .mdx pages).
Status: draft for Maya's review; built from my hunt ahead of `inspiration.md`, so the steal
list may adjust details, not structure. Lo-fi wireframes in Figma are **not** in this step
(brief: do not touch Figma yet).

---

## 1. Information architecture

### Navigation model: docs shell = top bar + left section nav + right "On this page"

Why: docs are public and read-first, so they get their own shell, not the app's 232 px rail
(evaluators read without an account). Docs are a **hub-and-spoke with a sequence inside**:
people jump in from search or a link (spoke), then follow a path (Learn track, tutorial)
via pager and `<Next>`. A persistent left nav gives orientation and the "where am I" answer;
the right TOC serves long lessons; ⌘K search is the fastest route for most visits.

- **Top bar (56 px):** Ruveqalabs mark + "Docs" · search field ("Search docs", shows `⌘K`) ·
  "Back to app" (signed in) · theme switch · **Sign in** (visitor) / avatar (signed in).
- **Left nav (264 px, sticky, own scroll):** 4 groups as headings; sections as disclosure
  buttons (`aria-expanded`); the current section open, others closed; current page marked
  with bar + weight + `aria-current="page"` (never colour alone). Learn pages show a small
  status glyph per lesson (done ✓ / in progress ◐ / not started ○) with text in the
  accessible name ("The 8D method, done").
- **Content column:** max 68 ch measure (~720 px); breadcrumbs above H1.
- **Right TOC (224 px, sticky, ≥ 1280 px wide only):** label "On this page", H2 + H3, scroll-spy.
- **Foot of every page:** Feedback → prev/next pager → small footer.
- Skip link "Skip to content" is the first focusable element.

### Sitemap (left nav order from README.md; ✎ = page exists as draft, · = planned page)

```
/docs  ........................................... D01 Docs home
├─ START HERE
│  ├─ Get started
│  │  ├─ 1 What is Ruveqalabs ✎ ................... D07 explanation
│  │  └─ 2 Quick start: your first 8D ✎ ........... D06 tutorial
│  ├─ Learn quality and MES ...................... D02 Learn track overview
│  │  ├─ Module 1 · Quality basics (orders 1–3) · . lessons not written yet → "Coming soon" rows
│  │  ├─ Module 2 · Solving problems with 8D
│  │  │  ├─ 4 The 8D method, D0 to D8 ✎ ........... D03 lesson
│  │  │  ├─ 5 Describing a problem (5W2H, is/is not) ✎
│  │  │  ├─ 6 5-Why and the fishbone diagram ✎
│  │  │  └─ 7 Linked to is not caused by ✎
│  │  └─ Module 3 · MES and data
│  │     ├─ 8 What an MES is, and where it sits ✎
│  │     ├─ 9 Genealogy and traceability ✎ ........ D04 lesson (D13 on floor tablet)
│  │     └─ 10 Serialised and lot-based production ·
│  └─ Academy (P2) ................................ D11 Academy progress
├─ USING RUVEQALABS TODAY
│  ├─ NCRs and 8Ds · ├─ Data and imports · ├─ Documents
│  ├─ Floor tablet · ├─ Administration · └─ Audit and trust
├─ PLANNED
│  └─ Planned (one overview per sub-application, e.g. Ask the MES) ... D10
├─ LOOK THINGS UP
│  ├─ Reference
│  │  └─ Glossary ✎ ............................... D08
│  ├─ What's new
│  └─ Help
├─ (overlay) ⌘K Search ............................ D09
├─ (overlay/panel, P2) Ask the docs ............... D12
└─ (any unknown URL) Page not found / offline ..... D14
```

Quiz end screen (D05) and Term popover are in-page states, not URLs. Glossary entries are
anchors: `/docs/reference/glossary#ncr`.

---

## 2. Core flows

Notation: `Screen → action → Screen`. Each flow has a happy path and failure/edge paths.

### F1 — Learn path: home → track → lesson → diagram → playground → quiz → next lesson

Happy path
1. D01 Docs home → select **Learn quality and MES** card ("10 lessons · Start" / "Continue: Genealogy and traceability") → D02.
2. D02 → select lesson row "The 8D method, D0 to D8 · 10 min" → D03.
3. D03 → read goal line; hover/focus **8D** term → Term popover (definition + "Open in glossary") → Esc / move away → closed.
4. D03 → scroll to "The eight disciplines": Diagram `8d-steps` with D0 selected on load → select **D3** (click, or Tab into diagram then → ×3) → D3 highlighted, Part panel shows "D3 · Develop and execute an interim containment plan".
5. D03 → RoleTabs: select **Quality head** → panel swaps; choice remembered.
6. D03 → "Check yourself" Quiz → D05 states (Q1 of 3 → select option → **Check** → right/wrong + why → **Next question** … → end screen "You passed · 3 of 3").
7. D05 end screen / `<Next>` "Describing a problem with 5W2H…" → page marked complete (✓ in left nav, progress on D02) → next lesson.
8. For D04 Genealogy: Diagram `genealogy-trace` → select **Forward** → the lot and every reached part/place highlight → Playground `suspect-range`: drag **Start** handle to the die change, **Stop** handle to last part before fix → counts update "Parts to block and sort: 38 · Defective parts caught: 4 of 4" → TryIt → Quiz (4 questions) → `<Next>` "Serialised and lot-based production".

Failure / edge paths
- F1-a Quiz wrong answer: **Check** → "Not quite" (✕ icon + word) + why text → **Try again** clears the selection, keeps the why visible until a new option is chosen → **Check** again. Score counts first-try answers; end screen < 80 % → "You scored 2 of 4. Review the lesson and try again" with **Retake quiz** + **Continue anyway** (the next lesson is never locked).
- F1-b Check with no option chosen: **Check** disabled until an option is selected (and its accessible description says "Choose an answer first").
- F1-c Playground range misses a defect: Stop handle before a defective part → warning "Serial BR8047 is outside your range and could reach the customer." (warning icon + text) → **Show a good range** sets both handles.
- F1-d Handles collide: Start can't pass Stop (APG dependent min/max); dragging into the other handle stops at it.
- F1-e Next lesson not written yet (orders 1–3, 10): `<Next>` target shows "Coming soon" on D02; the link goes to D02 with that row highlighted instead of a 404.
- F1-f Progress store blocked (private browsing / storage off): page works; small note in D02 and quiz end screen: "Progress can't be saved in this browser." No error dialog.
- F1-g JavaScript fails: Diagram renders as an ordered list of part headings + text; Quiz renders questions with answers in a `<details>` "Show answer"; Steps render as a numbered list; Playground shows a static example with its formula.
- F1-h Visitor finishes a lesson: "Progress saved in this browser. **Sign in** to keep it on any device." (once per session, dismissible).

### F2 — Search (⌘K)

Happy path
1. Any page → ⌘K / Ctrl K / "/" / click top-bar search → D09 overlay opens, focus in input, page behind inert.
2. Empty query → **Recent** (last 5) + **Suggested** (Quick start, The 8D method, Glossary).
3. Type "suspect" → results grouped by section ("Learn quality and MES", "Reference") → each row: matched heading, page title as breadcrumb, one-line description; first row active.
4. ↓/↑ move active row (`aria-activedescendant`), ↵ opens → destination page scrolled to the heading, heading briefly highlighted (1.2 s) → overlay closed, focus on that heading.
5. ⌘↵ opens in new tab. Esc closes, focus returns to the trigger.

Failure / edge paths
- F2-a No results: "No results for 'supsect'" + "Did you mean **suspect**?" (if a close match) + links "Browse the glossary" / "Ask the docs" (P2) / "Tell us what you were looking for" (opens Feedback comment).
- F2-b Index loading (first open, slow network): skeleton rows (3) under the input; typing still accepted.
- F2-c Search unavailable (offline / index failed): inline message "Search isn't available right now. Use the menu on the left, or try again." + **Try again**.
- F2-d Query matches a planned feature: result shows a **Planned** badge (text, not colour only) → D10.
- F2-e Second Esc with text in input: first Esc clears text, second closes (APG).

### F3 — Tutorial steps (D06 Quick start)

Happy path
1. D01 "Start here: Quick start · 15 min" or D07 `<Next>` → D06.
2. D06 → **Open the demo plant** (TryIt) → new tab with demo banner; D06 stays open.
3. Step 1 "Open the NCR" → tick **Done** → progress "1 of 6 done", bar 1/6; step gets ✓ and "Done" in its heading's accessible name.
4. … Step 6 "Submit for approval" → **Done** → "6 of 6 done · Nice work" + quiz below + `<Next>` "The 8D method".
5. Leave and come back → ticks remembered; "Start over" clears (confirm inline: "Clear 6 ticks? **Clear** / **Keep**").

Failure / edge paths
- F3-a Demo sandbox not available (current state per components.md): TryIt shows a recording/screenshot frame with caption "Screen recording · the demo plant isn't open to visitors yet" instead of the button.
- F3-b Demo opens but fails to load: the demo tab's problem; D06 unchanged. TryIt has a secondary "Having trouble? Watch the recording" link.
- F3-c Steps ticked out of order: allowed; progress counts ticks, not position.
- F3-d Signed-in user on another device: account progress wins; if both exist, take the union of ticks.

### F4 — Glossary and Term

Happy path
1. Lesson (D03) → hover or focus **NCR** term (dotted underline + book glyph) → after 300 ms popover: "NCR (nonconformance report)" + definition + **Open in glossary**.
2. Popover → **Open in glossary** → D08 scrolled to `#ncr`, entry highlighted, focus on entry heading.
3. D08 → type "trace" in **Filter terms** → list narrows to "Traceability", "Genealogy"… ("2 terms" announced) → A–Z index letters with no matches are disabled.
4. D08 entry → **Copy link** (anchor) → toast "Link copied".

Failure / edge paths
- F4-a Touch (tablet): tap term → toggletip opens with ✕ close (no hover); tap outside or ✕ closes; second tap on term closes.
- F4-b Popover would cover the line being read: placement flips above/below; never covers the term itself.
- F4-c Filter no match: "No terms match 'xyz'. **Clear filter** · Search all docs (⌘K)".
- F4-d Deep link to a missing anchor `#foo`: page loads at top with inline note "That term isn't in the glossary yet."

### F5 — Ask the docs (P2, AI, Iris)

Happy path
1. D09 → type a question ("how do I pick a suspect range") → first row "✦ Ask the docs: 'how do I pick a suspect range'" → ↵ → D12 (panel inside the same overlay, wider).
2. D12 → streaming answer in plain words, each claim with a numbered citation → citation chips list the pages ("Genealogy and traceability › Start and stop points").
3. Citation chip → page at that heading, overlay closed.
4. Under answer: "Was this answer helpful? Yes / No" + "AI can be wrong. Check the cited pages."

Failure / edge paths
- F5-a Not covered: "The docs don't cover this yet." + closest pages (if any) + "Tell us what you needed" → no invented answer.
- F5-b Error / timeout: "Couldn't get an answer. **Try again** or use search results." Search results remain one keystroke away (**Back to results**).
- F5-c Visitor rate limit: "You've asked a lot of questions. **Sign in** for more, or use search."

### F6 — 404, offline, error (D14)

1. Unknown URL `/docs/learn/serial-lot` → D14 inside full shell: "We couldn't find that page" + search field focused prefilled with slug words ("serial lot") + 3 suggestions + "Back to Docs home".
2. Offline (navigation fails) → D14 offline variant: "You're offline. Pages you've opened before may still work." + **Try again**.
3. Content error (page fails to render) → D14 error variant: "This page didn't load." + **Reload** + "Report a problem".
4. Planned page URL → never a 404; goes to D10.

---

## 3. Screen inventory

States key: **default / empty / loading / error / success** plus named states. Every page
D01–D08, D10–D12 also has: visitor vs signed-in top bar, loading skeleton, light mode.

| id | screen | purpose | key components | states |
|---|---|---|---|---|
| D01-docs-home | Docs home | Orient; route to Start here, product sections, Learn, search | Top bar, search hero (opens D09), "Continue where you left off" card, group cards (Start here / Using Ruveqalabs today / Planned / Look things up), Learn track card with progress, What's new strip | default (visitor, no progress) · **continue** (has progress) · signed-in · loading skeleton · empty-continue (hidden, not an empty box) · error (section list failed → plain links list) |
| D02-learn-track | Learn track overview | See modules, lessons, time, own progress | Page header, module groups (1–3), lesson rows (order, title, time, status ✓/◐/○ + word, quiz score), "Coming soon" rows, progress summary "3 of 7 lessons · 2 quizzes passed", storage note | default (no progress) · in-progress · all-done (success) · coming-soon rows · progress-unsaved (storage blocked) · loading |
| D03-lesson-8d | Lesson: The 8D method | Learn D0–D8 with one example | Breadcrumbs, H1, goal/time line, Term, Note callout, Diagram `8d-steps` + Part panel, table, AI callout, RoleTabs, Quiz, Recap, `<Next>`, Feedback, pager, left nav, right TOC (scroll-spy) | default (D0 selected) · part-selected (D3) · term-popover-open · roletab-switched · quiz (see D05) · completed (✓ "Completed" chip in header) · no-JS (diagram as list) · loading |
| D04-lesson-genealogy | Lesson: Genealogy and traceability | Learn backward/forward trace and suspect range | as D03 + Diagram `genealogy-trace` (backward/forward), Playground `suspect-range`, TryIt, Tip + Note callouts | default (backward selected) · forward-selected · playground: default / dragging (handle focused, value bubble) / **missed-defect warning** / good-range (success) · TryIt recording fallback · completed · loading |
| D05-quiz | Quiz flow (in-page) | Check understanding, one question at a time | Quiz card: "Question 2 of 4", prompt, radio options, **Check**, feedback block, **Next question**, end screen | unanswered (Check disabled) · option-selected · checked-right (✓ "Correct" + why) · checked-wrong (✕ "Not quite" + why + **Try again**) · retry · end-passed ("You passed · 4 of 4", Next lesson) · end-not-passed ("2 of 4", **Retake**, Continue anyway) · previously-passed (on revisit: "You passed on 6 Dec · Retake") · no-JS (answers in details) |
| D06-tutorial-quickstart | Tutorial: Quick start | Do a first 8D in the demo plant | Header, Note, TryIt, Steps (6) with Done checkboxes + progress bar "n of 6 done", AI callout, Tip callout, Start over, Quiz, `<Next>` | default (0 of 6) · in-progress (2 of 6) · all-done (success) · start-over-confirm · TryIt available / recording fallback · loading |
| D07-explain-what-is | Explanation: What is Ruveqalabs | Understand product and NCR lifecycle | Diagram `ncr-lifecycle` (Draft → Closed, two loops) + Part panel, sub-products table (with Planned badges), RoleTabs, TryIt, Quiz, `<Next>` | default · part-selected · role-switched · loading |
| D08-glossary | Glossary | Look up a term; deep-link target | Header, Filter field, A–Z index (sticky), entries (heading + anchor + definition + Copy link + "Used in" lessons) | default · filtered · no-match (empty) · anchor-target highlighted · link-copied toast · missing-anchor note |
| D09-search | Docs search (⌘K overlay) | Find any page/heading fast | Modal: input, recent, suggested, grouped results, active row, keyboard footer (↵ select · ↑↓ navigate · esc close), Ask the docs row (P2) | empty-query (recent + suggested) · no-recent (first visit: suggested only) · typing/loading skeleton · results · no-results · error/offline · planned-badge result |
| D10-planned-module | Planned module page | Say what's coming, no false promises | Header with **Planned** badge (text), "What it will do", "What you can do today" links, "Tell us you need this" (Feedback) | default · feedback-sent (success) |
| D11-academy-progress (P2) | Academy progress | See paths, lessons done, scores, badges | Path cards (progress bar + "3 of 7"), lesson table (status, score, date), badge (earned / locked with text), "Saved in this browser" vs account | empty (nothing started → "Start the Learn track") · in-progress · path-complete (badge earned, success) · visitor (browser-only note + Sign in) · loading · error |
| D12-ask-docs (P2) | Ask the docs | Plain-words answer with citations | Iris-marked panel in search overlay, question echo, streaming answer, citation numbers + page chips, "AI can be wrong" note, helpful Yes/No, Back to results | idle · thinking/streaming · answered (with citations) · not-covered ("The docs don't cover this yet") · error · rate-limited |
| D13-lesson-floor-1024 | Lesson D04 on floor tablet | Same lesson at 1024×768, touch | Top bar (search icon button), left nav as drawer (hamburger), no right rail → "On this page" disclosure under header, 48 px targets, +2 px type, Term as toggletip, playground handles 48 px | default · nav-drawer-open · on-this-page open/closed · term-toggletip-open · playground dragging · quiz states (48 px option rows) |
| D14-not-found-offline | 404 / offline / error | Never strand the visitor | Full shell, message, search prefilled, 3 suggestions, Home link, Try again/Reload | not-found · offline · render-error |

Shared component states (for 🧩 Components): Term (rest, hover, focus, open, touch-open) ·
Callout ×4 · Diagram part (rest, hover, focus, selected) · RoleTabs (rest, hover, focus,
selected) · Steps item (open, done) · TryIt (button, recording) · Feedback (ask → yes-thanks /
no → comment → thanks) · Next (default, hover, page-completed) · Pager (prev only, next only,
both) · Breadcrumbs (2–4 levels, truncation of middle) · left-nav item (rest, hover, focus,
current, done/in-progress glyph, planned badge) · TOC item (rest, hover, active) · loading
skeleton (page, list rows, search rows).

---

## 4. Interaction map (for Zara's prototype)

Transitions: `push` = navigate (instant swap of content column; shell stays), `overlay`,
`smart-animate`, `dissolve`. Durations: 120 ms micro, 200 ms overlays, 240 ms smart-animate.

| from screen | trigger | target | transition | notes |
|---|---|---|---|---|
| any page | click top-bar search / key ⌘K | D09 (empty-query) | overlay, dissolve 200 ms, scrim | focus in input |
| D09 | type "suspect" (after-delay 300 ms in proto) | D09 results | smart-animate | first row active |
| D09 | ↓ / hover row | D09 next row active | smart-animate 120 ms | |
| D09 | ↵ / click "Start and stop points" | D04 scrolled to heading | close overlay + push | heading highlight 1.2 s |
| D09 | type "supsect" | D09 no-results | smart-animate | "Did you mean suspect?" |
| D09 | click "Ask the docs" row | D12 streaming → answered | smart-animate (panel widens) | Iris accent |
| D12 | click citation chip | D04 at heading | close overlay + push | |
| D12 | click "Back to results" | D09 results | smart-animate | |
| D09 / D12 | Esc / click scrim | previous page | dissolve 200 ms | focus back to trigger |
| D01 | click Learn track card | D02 | push | |
| D01 | click "Continue: Genealogy…" | D04 | push | |
| D01 | click Quick start card | D06 | push | |
| D01 | click Planned card / "Ask the MES" | D10 | push | |
| D02 | click lesson row "The 8D method" | D03 | push | |
| D02 | click "Coming soon" row | none | — | row not interactive; tooltip-free, label says "Coming soon" |
| left nav | click section header | same page, group expands | smart-animate 200 ms (height) | chevron rotates |
| left nav | click page | that page | push | `aria-current` moves |
| D03 | hover/focus Term "8D" (after-delay 300 ms) | Term popover open | dissolve 120 ms | stays while hovered |
| Term popover | click "Open in glossary" | D08 `#8d` highlighted | push | |
| Term popover | Esc / mouse leave (300 ms) | popover closed | dissolve | |
| D03 | click diagram part D3 | D03 part-selected D3 | smart-animate 240 ms | part highlight + panel content swap |
| D03 | key → on diagram | next part selected | smart-animate | |
| D03 | click RoleTab "Quality head" | role panel swapped | dissolve 120 ms | |
| D03 | click TOC item | scroll to heading | scroll-to (instant in proto) | TOC active moves |
| D03/D04/D06/D07 | click option in Quiz | D05 option-selected | smart-animate 120 ms | Check enabled |
| D05 option-selected | click **Check** (right) | D05 checked-right | smart-animate | ✓ Correct + why |
| D05 option-selected | click **Check** (wrong) | D05 checked-wrong | smart-animate | ✕ Not quite + why |
| D05 checked-wrong | click **Try again** | D05 unanswered (same Q) | smart-animate | |
| D05 checked-right | click **Next question** | D05 next Q unanswered | smart-animate (slide 16 px) | focus to question |
| D05 last Q checked | click **See results** | D05 end-passed / end-not-passed | smart-animate | |
| D05 end-not-passed | click **Retake quiz** | D05 Q1 unanswered | smart-animate | |
| D05 end-passed / `<Next>` | click "Describing a problem…" | next lesson (page) | push | left-nav ✓ on finished lesson |
| D04 | click diagram "Forward" | D04 forward-selected | smart-animate 240 ms | path highlight |
| D04 | drag Start/Stop handle | playground state (dragging → missed-defect / counts) | drag + smart-animate | proto: 3 preset positions |
| D04 | click **Show a good range** | playground good-range | smart-animate 240 ms | warning disappears |
| D04/D06/D07 | click TryIt | demo tab (external) / recording frame | open in new tab / overlay (recording) | proto: recording variant |
| D06 | click step **Done** | D06 progress n+1 | smart-animate 120 ms | bar + "n of 6 done" |
| D06 | click "Start over" | start-over-confirm inline | smart-animate | **Clear** → 0 of 6 |
| D06 last Done | — | D06 all-done | smart-animate | "6 of 6 done" |
| any page | Feedback **No** | comment box | smart-animate | **Send** → thanks |
| any page | Feedback **Yes** | thanks | smart-animate | |
| any page | pager Prev/Next card | prev/next page | push | |
| any page | breadcrumb link | section/home | push | |
| D08 | type in Filter | D08 filtered / no-match | smart-animate | |
| D08 | click letter "G" | scroll to G | scroll-to | |
| D08 | click Copy link | toast "Link copied" | dissolve, auto-hide 2 s | |
| D13 | tap hamburger | nav drawer open | overlay slide-in left 200 ms | scrim, Esc/scrim closes |
| D13 | tap Term | toggletip open | dissolve 120 ms | ✕ to close |
| D13 | tap "On this page" | disclosure open/closed | smart-animate | |
| D14 | click suggestion / Home | page / D01 | push | |
| D14 offline | click **Try again** | last page | push | |
| visitor top bar | click **Sign in** | app sign-in (external) | — | not prototyped |

---

## 5. Accessibility plan

- **Targets:** laptop: primary controls ≥ 44×44 (Check, Next, Done checkbox hit area, diagram parts, handles), all others ≥ 24×24 (WCAG 2.5.8). Floor (D13): every target ≥ 48×48 with 8 px between.
- **Focus order (D03/D04):** Skip link → top bar (logo, search, theme, sign in) → left nav → breadcrumbs → H1 … content in reading order (term buttons, diagram group, part panel, role tabs, quiz, Next) → Feedback → pager → right TOC last (it is a shortcut, duplicates content). Visible focus ring on every control (Signal focus token, 2 px, offset 2).
- **Overlays:** D09/D12 are modal dialogs (`aria-modal`, focus trapped, Esc closes, focus returns). Term popover is non-modal: Esc closes, focus stays on the term; content hoverable and persistent (WCAG 1.4.13). Nav drawer (D13) modal.
- **Live feedback:** quiz result, playground counts, glossary filter count, step progress → `role="status"` (polite). Missed-defect warning → polite too (not assertive; it updates while dragging).
- **Diagram:** parts in a roving-tabindex group, arrows move, Enter/Space select; part panel labelled by the selected part title; no-JS/AT gets ordered list of headings.
- **Sliders:** two `role="slider"` thumbs, dependent min/max, `aria-valuetext` "Serial BR8012, 10:42".
- **Never colour alone:** right/wrong = icon + word; lesson status = glyph + word; current nav item = bar + weight; Planned = text badge; scroll-spy = bar + weight.
- **Motion:** honour `prefers-reduced-motion` (no smart-animate slides; instant swaps).
- **Contrast:** Leo checks text and non-text (handles, part outlines, focus) ≥ 3:1 / 4.5:1 in dark and light.
- **Headings:** one H1; components don't introduce heading levels out of order (Part titles are H3 under the section H2).

## 6. Responsive plan

| frame | used for | what changes |
|---|---|---|
| 1440×900 laptop (main) | D01–D12, D14 | full shell: left nav 264 + content 720 + right TOC 224 |
| 1280 | (check only) | right TOC stays; content gutters shrink |
| 1024×768 floor tablet | D13 (and check D03, D06) | left nav → drawer; right TOC → "On this page" disclosure under header; search → icon button; reading type +2 px; 48 px targets; Term = toggletip; diagram Part panel moves **below** the diagram |

No phone layouts (brief: phones not allowed on site).

## 7. Open questions for Maya / Director

1. D02 lessons 1–3 and 10 don't exist yet: show "Coming soon" rows (my proposal) or hide them?
2. Quiz score for Academy: first-try score (proposed) or best score?
3. RoleTabs remembered choice: also used to pre-select role on D07 for visitors who picked a role elsewhere (proposed yes).
4. D12 lives inside the search overlay (proposed) rather than a separate page — confirm with Leo's layout.
