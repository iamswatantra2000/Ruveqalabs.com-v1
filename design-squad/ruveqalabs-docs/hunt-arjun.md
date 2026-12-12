# Hunt — Arjun (UX Architect): interaction patterns and accessibility

Lens: how the best docs and design systems solve the *interactive* parts of a docs page
(shell, nav, search, popovers, quiz, steps, tabs, selectable diagrams, range handles,
touch targets). Searches/fetches: 11 (time-box ~10). Screen ids from `brief.md`.

Scores: Fit / Clarity / Craft / Freshness / Feasibility, each 1–5. Kept ≥ 18/25.

---

### Algolia DocSearch (as shipped on React, Tailwind, Vercel-style docs) — ⌘K search modal   score 23/25
(5 / 5 / 5 / 4 / 4)
URL: https://docsearch.algolia.com/docs/what-is-docsearch (live on react.dev, tailwindcss.com)
What's great: ⌘K / Ctrl K and "/" open a centred modal; focus lands in the input; results are
**grouped by page hierarchy** (section → page → heading) with the matched heading as the row
title and the page as a quiet breadcrumb; empty input shows **Recent** searches; a footer
legend shows `↵ to select · ↑↓ to navigate · esc to close`; no-results state echoes the
query and offers a next step. v5 adds an "Ask AI" entry inside the same modal, so search
and AI answers share one entry point.
Use it for: D09 (whole overlay: grouping, recent, keyboard footer, no-results), D12 (Ask the
docs as a row at the top of D09 results, "Ask the docs about '<query>'"), D01 (search field
in hero opens the same overlay).
Avoid from it: the "Search by Algolia" brand footer; heavy result snippets with 3 lines of
highlighted text (noise in a calm reading UI) — one line of description is enough.

### WAI-ARIA APG — Combobox with listbox popup (aria-activedescendant)   score 22/25
(5 / 4 / 4 / 4 / 5)
URL: https://www.w3.org/WAI/ARIA/apg/patterns/combobox/examples/combobox-autocomplete-list/
What's great: DOM focus **stays in the input** while ↑/↓ move a visual highlight via
`aria-activedescendant`; typing always returns to filtering; Esc closes, second Esc clears;
`aria-expanded` mirrors the popup. Script must scroll the active option into view.
Use it for: D09 (search overlay keyboard model + a11y spec for Dev Squad), D08 (glossary
filter field — simpler version without popup: filter list in place, announce
"12 terms" in a `role="status"`).
Avoid from it: the visible "open list" button — not needed in a modal search.

### NN/g — Tables of contents (sticky right-rail "On this page", scroll-spy)   score 21/25
(5 / 5 / 3 / 4 / 4)
URL: https://www.nngroup.com/articles/table-of-contents/
What's great: evidence-based rules — sticky only in a rail; **highlight the section being
read** as the user scrolls; right rails suffer "right-rail blindness" so use plain styling
and a literal label "On this page"; collapsible sticky TOCs failed in testing (people
didn't notice them).
Use it for: D03, D04, D06, D07 (right TOC with scroll-spy, H2 + H3 only, label "On this
page"), D13 (no right rail at 1024 → TOC becomes a non-sticky "On this page" disclosure
under the page header, open by default, not a floating pill).
Avoid from it: nothing to avoid; just don't animate the highlight more than a 120 ms
indicator slide.

### WAI-ARIA APG — Tabs (manual vs automatic activation) + Disclosure nav   score 22/25
(5 / 4 / 4 / 4 / 5)
URL: https://www.w3.org/WAI/ARIA/apg/patterns/tabs/ (and /patterns/disclosure/examples/disclosure-navigation/)
What's great: one Tab stop per tablist, ←/→ move (wrap), Home/End; **automatic activation**
is fine when panels are already in the DOM (true for RoleTabs — all roles are in the page).
The disclosure-navigation example (buttons with `aria-expanded` + plain link lists) is the
right model for a docs left nav — not `role="tree"`, which forces arrow-key-only movement
that sighted keyboard users don't expect on a website.
Use it for: D03, D07 (RoleTabs: automatic activation, remembered across pages, panel keeps
`tabindex=0` when it has no focusable child), all docs pages (left nav groups as disclosure
buttons, current page `aria-current="page"`), quiz options (radio group model — arrows move
selection, Space/Enter don't submit; **Check** is a separate button).
Avoid from it: treeview for the nav (APG tree is for app widgets; on a site nav it breaks
Tab expectations).

### WAI-ARIA APG — Multi-thumb slider (range)   score 21/25
(5 / 4 / 3 / 4 / 5)
URL: https://www.w3.org/WAI/ARIA/apg/patterns/slider-multithumb/
What's great: each thumb is its own `role="slider"` in the Tab order; **the lower thumb's
max is the upper thumb's value and vice versa**, updated live; `aria-valuetext` carries a
human value ("Serial BR8012, 10:42") instead of a number; Tab order never changes when
thumbs cross.
Use it for: D04/D13 `suspect-range` Playground — Start handle and Stop handle as two sliders
over the part timeline; ←/→ one part, PageUp/PageDown 10 parts, Home/End ends; live counts
in a `role="status"` region (polite) so screen readers hear "Parts to block and sort: 38".
Avoid from it: APG's tiny 20 px thumbs — ours are 24 px visual inside a 44 px hit area
(48 px in floor mode).

### GOV.UK Design System — Step by step navigation   score 20/25
(4 / 5 / 4 / 3 / 4)
URL: https://design-system.service.gov.uk/patterns/step-by-step-navigation
What's great: 8 rounds of research incl. disabled and low-digital-literacy users; numbered
steps you open one at a time; "and"/"or" sub-steps as real headings so screen-reader users
can tell routes apart; finding: **link forward, never loop back** between journeys.
Use it for: D06 (Steps: numbered, step title as heading, the **Done** checkbox inside each
step; progress "2 of 6 done" as text + bar; "Start over" link), D02 (lesson list as a
numbered module path with status per lesson).
Avoid from it: show/hide accordion per step for the tutorial — our steps are short and
read in order, so all stay open; collapsing hides the instructions people follow.

### Inclusive Components (Heydon Pickering) + WCAG 1.4.13 — Tooltips vs toggletips   score 21/25
(5 / 4 / 4 / 3 / 5)
URL: https://inclusive-components.design/tooltips-toggletips/ ; NN/g https://www.nngroup.com/articles/tooltip-guidelines/
What's great: clear split — hover tooltips fail on touch; a **toggletip** is a button that
reveals the bubble on click/tap and announces it through a live region; Esc and click-outside
close it. NN/g: support keyboard "hover" (focus), keep it short, never hide task-critical info.
WCAG 1.4.13: popover content shown on hover/focus must be **dismissible (Esc), hoverable
(pointer can move into it) and persistent**.
Use it for: D03, D04, D07, D13 `<Term>` — a hybrid: laptop = hover/focus opens after
300 ms, stays while pointer is over term or card, Esc closes; tablet/touch = tap toggles
(toggletip) with a close button; the card holds the definition + "Open in glossary" link,
so it is a non-modal **popover** (`aria-expanded` on the term button), not `role=tooltip`
(tooltips can't contain links).
Avoid from it: Radix HoverCard as-is (its docs say it is for sighted users only and ignored
by screen readers) — we need the term reachable for everyone.

### Stripe Docs — three-column shell, prev/next, feedback, "Ask AI"   score 22/25
(5 / 5 / 5 / 4 / 3)
URL: https://docs.stripe.com/ (any guide page)
What's great: quiet top bar (logo, product switcher, search, sign-in), grouped left nav with
section headers and the current page indicated by weight + bar (not colour alone), right
"On this page" with scroll-spy, breadcrumbs above H1, "Was this page helpful? Yes/No"
followed by an optional text box, and an AI assistant reached from search that cites the
pages it used.
Use it for: docs shell on all pages (D01–D12, D14), Feedback (Yes/No → comment → thanks),
prev/next pager, signed-in vs visitor top bar, D12 citations as page chips.
Avoid from it: dense multi-language code tabs and the very long left nav that never
collapses — we collapse non-current groups.

### MDN / Vercel docs — prev/next pager and 404 with search   score 19/25
(4 / 4 / 4 / 3 / 4)
URL: https://developer.mozilla.org/ ; https://vercel.com/docs
What's great: pager at the foot of each page shows direction label + page title
("Previous · What an MES is" / "Next · Serialised and lot-based production") as two large
cards; MDN's 404 keeps the full shell and search so the visitor is never stranded.
Use it for: D03, D04, D06, D07 (pager under Feedback), D14 (404 inside the docs shell with
search focused and three suggested pages; offline/error variant).
Avoid from it: MDN's busy header and ads.

---

## What I'd tell the Director for the steal list

- **Shell:** Stripe 3-column + APG disclosure nav + NN/g right-rail TOC with scroll-spy.
- **Search (D09) + Ask (D12):** DocSearch grouping/footer/recent + APG combobox keyboard model; Ask the docs as the first row.
- **Term:** hover-or-focus popover on laptop, toggletip on touch, WCAG 1.4.13 rules.
- **Quiz (D05):** radio-group options + separate **Check**; feedback in `role="status"`, icon + word, focus moves to the feedback heading, then **Next question**.
- **Steps (D06):** GOV.UK numbered steps, all open, Done checkbox + text progress.
- **Diagram:** parts as a roving-tabindex group (←/→/↑/↓ move, Enter/Space select — or automatic select on arrow, like tabs), Part panel = tabpanel; no-JS = ordered list of headings.
- **suspect-range:** APG multi-thumb slider with `aria-valuetext` and polite live counts.
- **Floor (D13):** 48 px targets (Material/floor rule), 44 px minimum on laptop for primary controls, 24 px absolute minimum (WCAG 2.5.8).

Sources: W3C WAI-ARIA APG (slider-multithumb, tabs, combobox, treeview), GOV.UK Design
System step-by-step pattern, NN/g (tables of contents, tooltip guidelines), Inclusive
Components (tooltips & toggletips), Radix HoverCard docs, Algolia DocSearch, Stripe/MDN/Vercel docs.
