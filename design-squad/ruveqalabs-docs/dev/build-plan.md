# Build plan: Docs tab (`/docs`), Dev Squad

Owner: Kabir (Tech Lead). Date: 2026-12-07. Figma file `XTW1yitlTpAoDUQXqKsReg`.
Inputs: `../brief.md` (canonical learner state), `../flows.md`, `../motion-spec.md`, `../tokens.json`,
`../screens.md` (node ids), `../decisions.md`, `frontend/content/docs/` (README.md, components.md, .mdx).
Reference renders: `fidelity/figma/*.png` (one per D-screen, 1440 wide; D13 at 1024).

## Done means
- Every D01–D14 route renders from real `.mdx` content and matches `fidelity/figma/` at 1440 (D13 at 1024), dark and light.
- Every component in components.md works with keyboard, touch (floor density), no-JS fallback, reduced motion.
- `npm run typecheck`, `npm run lint` (incl. raw-colour check) and `npm run build` pass. Signal untouched.
- Non-content states reachable with `?state=` for fidelity screenshots (table below).

## 1. Stack (repo stack kept; only MDX pieces added)
| Layer | Choice | Why |
|---|---|---|
| Framework | Next.js 16.5 App Router, React 19.3, TS 6 (existing) | repo stack |
| Styling | Tailwind v4 + Signal theme (existing) + `src/styles/docs.css` (new) | Signal never edited; docs additions live in their own file |
| MDX | `next-mdx-remote@6.0.0` (`compileMDX` in RSC) | one function compiles MDX with our component map inside a server component; no client bundle for content; verified with Next 16/React 19 (all routes 200) |
| Frontmatter | `gray-matter@4.0.3` | read frontmatter for nav/lists/search without compiling MDX |
| GFM | `remark-gfm@4.0.1` | tables in lessons |
| Callouts, ids, title/goal | own remark plugin `remark-docs.ts` (+ `unist-util-visit@5.2.0`, `github-slugger@2.0.0`, `@types/mdast@4.0.4` dev) | GitHub alert syntax isn't in remark-gfm; heading ids + TOC in the same pass |
| Icons | `lucide-react` (existing) | Figma Docs/Icon/* are Lucide 16 px / 1.5 stroke copies; use the library, don't export SVGs |
| Logo | Signal `assets/Logos/ruveqalabs-horizontal-{dark,light}.svg` via next/image | same as app TopBar; Figma's theme-aware logo = these two files |
| Motion | CSS transitions with Signal `duration-*` + `--ease-out/in` | motion-spec only uses opacity/transform/colour, ≤ 240 ms; no library needed. Revisit only if smart-animate panel height needs it (grid-rows trick first) |
| Popover/dialog | native `<dialog>` + `popover` API / hand-rolled APG patterns | repo has no Radix; landing already uses `<dialog>`; avoid a new dependency unless a11y work proves it needed (raise with Kabir first) |
| Tests | Playwright fidelity + axe (to add in ③ when Rohan sets up `tests/`) | |

Rendering: root layout already reads cookies (theme), so docs pages render per request; `generateStaticParams` + `dynamicParams = false` still define the URL set and give a 404 for unknown pages. `compileMDX` is wrapped in React `cache`.

Fonts: Inter, Funnel Display, IBM Plex Mono already self-hosted in globals.css. Nothing to add.

## 2. Token map
Figma variables (collection Color, modes Dark/Light) are Signal's runtime vars 1:1. Theme switch = `data-theme` on `<html>`.

### Colour (both modes come from Signal tokens.css)
| Figma variable | CSS var | Tailwind |
|---|---|---|
| bg/canvas · surface · raised · sunken | `--bg-canvas` … | `bg-canvas` `bg-surface` `bg-raised` `bg-sunken` |
| border/subtle · default · strong · control | `--border-*` | `border-subtle` `border-default` `border-strong` `border-control` (also `bg-default` for 1 px dividers) |
| fg/primary · secondary · muted · on-accent | `--fg-*` | `text-fg-primary` `text-fg-secondary` `text-fg-muted` `text-fg-on-accent` |
| accent/bg · hover · fg · subtle | `--accent-*` | `bg-accent-bg` `hover:bg-accent-hover` `text-accent-fg` `bg-accent-subtle` `border-accent-bg` |
| success|warning|danger|info / fg·bg·border·solid | `--success-fg` … | `text-success-fg` `bg-success-bg` `border-success-border` `bg-success-solid` (same for warning, danger, info) |
| ai/fg · bg · border · solid (Iris, AI only) | `--ai-*` | `text-ai-fg` `bg-ai-bg` `border-ai-border` `bg-ai-solid` |
| focus/ring | `--focus-ring` | `focus-ring` utility / `:focus-visible` base (shadow-focus) |
| overlay/scrim | `--overlay-scrim` | `bg-overlay-scrim` |

### Spacing, radius, size, effects
| Figma | Tailwind |
|---|---|
| space/1…32 (4 px grid) | default scale (`--spacing: 4px`): space/3 = `p-3`, space/6 = `gap-6` |
| radius/input 6 · button 8 · card 12 · overlay 14 · full | `rounded-input` `rounded-button` `rounded-card` `rounded-overlay` `rounded-full` |
| radius/docs/inline 4 (new) | `rounded-docs-inline` |
| size/control-sm 32 · md 36 · lg 44 · floor 48 | `h-control-sm` `h-control-md` `h-control-lg` `h-control-floor` |
| shadow toast · overlay · focus | `shadow-toast` `shadow-overlay` `shadow-focus` |
| duration fast 120 · base 180 · slow 240 · stream 30/word | `duration-fast` `duration-base` `duration-slow` `duration-stream` |
| easing out / in | `ease-docs-out` `ease-docs-in` (new, map to Signal `--ease-out/in`) |

### Layout/Docs (new, `docs.css`; floor values under `[data-density="floor"]`)
| Figma Layout/Docs | CSS var | Tailwind spacing key | desk | floor |
|---|---|---|---|---|
| topbar-h | `--docs-topbar-h` | `docs-topbar` (`h-docs-topbar`, `top-docs-topbar`) | 56 | 64 |
| nav-w | `--docs-nav-w` | `docs-nav` | 264 | drawer |
| toc-w | `--docs-toc-w` | `docs-toc` | 224 | hidden |
| content | `--docs-content` | `docs-content` | 720 | 784 |
| prose | `--docs-prose` | `docs-prose` | 672 | 784 |
| wide | `--docs-wide` | `docs-wide` | 1008 | 784 |
| part-panel-w | `--docs-part-panel-w` | `docs-part-panel` | 288 | full width, below |
| gap | `--docs-gap` | `docs-gap` | 64 | |
| page-pad-top / bottom | `--docs-pad-top/bottom` | `docs-pad-top` / `docs-pad-bottom` | 48 / 96 | |
| search-overlay-w | `--docs-search-w` | `docs-search` | 640 (D12: 800) | |
| density navRowH | `--docs-nav-row-h` | `docs-nav-row` | 32 | 48 |
| density quizOptionMinH | `--docs-quiz-option-min-h` | `docs-quiz-option` | 48 | 56 |
| density stepCheckbox | `--docs-step-checkbox` | `docs-checkbox` | 20 | 28 |
| density target | `--docs-target` | `docs-target` | 36 | 48 |

### Type (Figma text styles Docs/* → `@utility` in docs.css). Figma wins over tokens.json.
| Figma style | Utility | Spec |
|---|---|---|
| Docs/H1 | `type-docs-h1` | Funnel Display 32/40 600 −0.5 |
| Docs/H2 | `type-docs-h2` | 24/32 600 −0.25 |
| Docs/H3 | `type-docs-h3` | 20/28 600 |
| Docs/H4 | `type-docs-h4` | Funnel Display Medium 16/24 500 |
| Docs/Lead | `type-docs-lead` | Inter 18/28 400 |
| Docs/Body | `type-docs-body` | Inter 16/26 400 (prose colour fg/secondary) |
| Docs/Small · Small Strong | `type-docs-small` · `type-docs-small-strong` | 14/22 400 · 600 |
| Docs/Caption | `type-docs-caption` | 13/20 400 |
| Docs/Code | `type-docs-code` | IBM Plex Mono 13/20 500 |
| UI/Button | `type-docs-button` | Inter 14/20 600 |
| UI/Label (eyebrow, group labels) | `type-label` (Signal) | 11/14 600 +0.6 uppercase |
| stat (quiz score, Academy) | `type-docs-stat` | Funnel Display 24/32 600 |
| Docs/Floor/H1 · Body · Strong | `type-docs-floor-h1` · `type-docs-floor-body` · `type-docs-floor-strong` | 34/42 600 · 18/28 500 · 18/28 600 |
| prose (plain Markdown) | `.docs-prose` class | h2/h3 spacing 48/12 · 32/8, links, lists, inline code, tables |

## 3. Components (Figma → code). Nisha builds all of these in `src/features/docs/components/`
One file per component, kebab-case filename, named export. MDX names in **bold** must not change (content uses them); register them in `components/mdx-map.tsx`.

| Figma (node) | Code | Props / variants → states |
|---|---|---|
| Docs/Callout 69:1545 | **Callout** `callout.tsx` | `type: note\|tip\|warning\|ai\|todo`; icons info / target / triangle-alert / (AI chip, no icon); todo = dashed, dev only (plugin already strips it in prod) |
| Docs/Term 69:1557 + Term popover 69:1586 | **Term** `term.tsx` (server wrapper) + `term-popover.tsx` (client) | `id`; states rest/hover/focus/open; Desk = hover 300 ms delay, Touch = toggletip with ✕; definition from Rohan's `getGlossaryEntry(id)`; "Open in glossary" |
| Docs/Quiz card 71:1368, Quiz option 71:1202 | **Quiz**, **Question**, **Option** `quiz/*.tsx` | Quiz `id`; Question `prompt`, `why`; Option `correct?`. Card states Unanswered · Selected · Correct · Wrong · End passed · End below 80 % (+ "Continue anyway" link) · previously passed; keys 1–n pick; no-JS = details "Show answer"; saves first-try score via progress API |
| Docs/Steps 73:999, Step 73:998 | **Steps**, **Step** `steps.tsx` | Steps `id`; Step `title`; Todo/Done; progress "n of m done" + Progress bar; Start over with inline confirm |
| Docs/TryIt 73:1116 | **TryIt** `try-it.tsx` | `href`; Mode Button (Secondary on lessons, Primary on tutorial: prop `emphasis`) · Recording (ships first: "Screen recording · Demo plant coming soon") |
| Docs/RoleTabs 73:1215, Role tab 73:1136 | **RoleTabs**, **Role** `role-tabs.tsx` | Role `name`; tab states default/hover/focus/selected; remembered role (progress API) |
| Docs/Diagram frame 65:991 + Part panel 65:943 / 92:11715 | **Diagram**, **Part** `diagram/diagram.tsx`, `diagram/part-panel.tsx` | Diagram `name`; Part `id`, `title`; Layout Beside (desk, panel 288) / Below (floor); "n of m" + ← →; roving tabindex; first part selected; no-JS ordered list |
| Docs/Diagram/8d-steps 67:564, ncr-lifecycle 67:1683, fishbone 67:2168, genealogy-trace 68:841, isa95-levels 69:678 | `diagram/figures/<name>.tsx` (SVG, Signal tokens) | `selected` part id; part states default/hover/focus/selected (+ dimmed for genealogy only, fg/muted not opacity) |
| Docs/Playground/* (suspect-range 69:2042, problem-statement 71:848, five-why 72:684, oee 73:1344, cpk 74:718, control-chart-rules 77:776) | **Playground** `playground/playground.tsx` + `playground/<name>.tsx` | `name`; states per Figma (Default/Good range/Too tight; Example/With checks/Copied; In progress/Complete/Print; Default/Invalid; Off-centre/Centred; In control/Rule 1/Rule 2). suspect-range data per decisions (BR8010–BR8065 …) |
| Docs/Feedback 75:580 | **Feedback** `feedback.tsx` | Ask · Yes thanks · No comment · Sent. Rendered by the page shell (MDX `<Feedback />` stays a no-op) |
| Docs/Next 75:613 | **Next** `next-card.tsx` | `href`, children = title; Default · Hover · Page completed; Coming soon pill when target not written (links to /docs/learn) |
| Docs/Pager 75:649 | `pager.tsx` | `prev?`, `next?` {href,title} → Both / Previous only / Next only |
| Docs/Breadcrumbs 67:1093 (+Floor 92:6121) | `breadcrumbs.tsx` | `items[]`; 2/3/4 levels, middle truncation; density |
| Docs/Page header 69:1499 (+Floor 92:6179) | `page-header.tsx` | `type`, `eyebrow` ("Lesson 4 of 10"), `title`, `lead`, `goal?`, `time?`, `updated?`, `completed?`, density |
| Docs/Status pill 68:235 | `status-pill.tsx` | Planned · Coming soon · Draft · In progress · Done · Not started |
| Docs/Type pill 68:250 | `type-pill.tsx` | Lesson · Tutorial · How-to · Explanation · Reference · Release note |
| Docs/Progress bar 68:260 | `progress-bar.tsx` | `value` 0–100 (scaleX fill) |
| Docs/Code chip 68:272 | `code-chip.tsx` | ID · Serial · Lot · Path |
| Docs/Toast 68:305 / 96:11149 | `toast.tsx` | Saved (visitor) · Saved (signed in) · Storage blocked · Link copied |
| Docs/Table 69:1612 | `.docs-prose table` (CSS) — Nisha may refine in docs.css | Header · Default · Hover rows; ids in mono |
| Glossary entry (D08) | **Entry** `glossary-entry.tsx` | `id`, `term`; anchor heading, Copy link, "Used in" (from Rohan's index) |
| Docs/Lesson card 79:758 · Section card 79:856 | `lesson-card.tsx` · `section-card.tsx` | Status Not started · In progress · Done · Coming soon · Planned |
| Keycap (in Top bar, Part panel, Search footer) | `keycap.tsx` | label |

### Rohan's components (shell, overlays) in `src/features/docs/shell|search|ask/`
| Figma (node) | Code | Props / states |
|---|---|---|
| Docs/Top bar 67:1803 | `shell/top-bar.tsx` (foundation exists) | `signedIn` → Visitor (Open app + Sign in) / Signed in (Open app + "You"); search opens overlay; floor: 64 high, icon search, menu button |
| Docs/Left nav 67:904, Nav group 67:903 (+96:8280/96:8370), Nav item 67:878, Nav lesson 96:7086 | `shell/left-nav.tsx` (foundation exists) | groups expand/collapse (`aria-expanded`), item Default/Hover/Current/Done/Coming soon ("Soon" pill), lesson glyph ✓/◐/○ + text in accessible name; density; floor = drawer (90:906) |
| Docs/TOC 67:1010, TOC item 67:1009 | `shell/toc.tsx` (foundation exists) | scroll-spy Active (bar + weight), H2/H3; hides beside wide figures; floor disclosure (90:783) |
| Docs/Search overlay 78:751 (+ rows in 78:552, Unavailable 96:13643) | `search/search-overlay.tsx` (+ rows) | ⌘K / Ctrl K / "/"; Empty (recent + suggested) · Typing/loading · Results (grouped, active row) · No results ("Did you mean") · Unavailable; Ask row (Iris) last |
| D12 Ask panel (88:8764 / 88:8961 / 88:9120 / 96:12188) | `ask/ask-panel.tsx` | idle · streaming · answered · not covered · error · rate-limited. **No backend**: honest "coming soon" behaviour (see §4 D12) |

## 4. Screens → routes → states
`?state=` selects non-content states (dev and fidelity only; never needed by a reader). Real states (progress, signed-in) come from the progress layer and the cookie.

| id | Route | Figma (default / states) | `?state=` | Components |
|---|---|---|---|---|
| D01 | `/docs` | 81:2 returning / 81:404 first visit | `first-visit`, `loading`, `error` (default = canonical learner, returning) | top bar, left nav, Continue card, jobs row, Section cards, What's new rail |
| D02 | `/docs/learn` | 82:1147 / 96:14918 storage blocked / 96:15109 all done | `no-progress`, `all-done`, `storage-blocked`, `loading` | Page header, module groups, Lesson rows (Coming soon for 1–3, 10), progress card, toast/note |
| D03 | `/docs/learn/8d-method` | 83:873 / 83:2563 part D3 / 83:3041 term open / 88:9306, 88:9637 roles | `completed`, `loading`; part via `#d3`?—use `?part=d3`, role via `?role=quality-head` | Breadcrumbs, Page header, Term, Callouts, Diagram 8d-steps, table, RoleTabs, Quiz, Next, Feedback, Pager, TOC |
| D04 | `/docs/learn/genealogy-and-traceability` | 84:5054 / 84:5647 forward / 84:5943 too tight / 84:6371 good / 96:14475 recording | `?part=forward`, `?playground=too-tight\|good`, `completed`, `loading` | + genealogy-trace, suspect-range, TryIt (Recording), Tip/Note |
| D05 | in-page Quiz on D04 | 84:7870 … 84:8965, 96:15495 passed before | `?quiz=selected\|correct\|wrong\|end-passed\|end-below\|passed-before` | Quiz |
| D06 | `/docs/get-started/quick-start` | 96:14184 0 of 6 / 85:5154 2 of 6 / 85:5601 all done / 96:13982 recording | `?steps=0\|2\|all`, `start-over-confirm` | Steps, TryIt (Primary), Callouts, Quiz, Next |
| D07 | `/docs/get-started/what-is-ruveqalabs` | 82:2 | `?part=<status>`, `?role=` | ncr-lifecycle, table with Planned pills, RoleTabs, TryIt, Quiz |
| D08 | `/docs/reference/glossary` | 83:1764 / 83:2074 filtered / 83:2321 no match / 96:12382 link copied | `?q=trace`, `?q=xyz`, `link-copied`; `#ncr` anchor highlight; missing anchor note | Filter, A–Z index, Entry |
| D09 | overlay on any page | 84:1297 empty / 84:1748 loading / 84:1027 results / 84:1524 no results / 96:12886 unavailable | `?search=open&q=suspect`, `&state=loading\|unavailable` | Search overlay |
| D10 | `/docs/planned/<slug>` (first: `spc-drift-early-warning`, needs Tara's .mdx) | 84:9171 | `feedback-sent` | Page header with Planned pill, Feedback |
| D11 | `/docs/academy` (P2) | 85:8635 / 96:12528 empty visitor | `empty`, `in-progress` (default), `complete`, `visitor`, `loading`, `error` | path cards, lesson table, badge |
| D12 | `/docs/ask` (P2) and the overlay's Ask row | 88:8764 answered / 88:8961 streaming / 88:9120 not covered / 96:12188 error | `streaming`, `answered`, `not-covered`, `error`, `rate-limited` | Ask panel. Honest behaviour: a real question shows "Ask the docs is coming soon. Until then, search the docs." + top search results; the designed states render only via `?state=` with fixture data, labelled "Preview" in dev |
| D13 | `/docs/learn/genealogy-and-traceability?density=floor` | 89:2 / 93:11252 forward / 90:783 TOC open / 90:906 drawer | `?density=floor` + `nav=open`, `toc=open`, `part=forward` | floor density wrapper: `data-theme="light" data-density="floor"` (Figma uses Signal **Light** values, not the Floor theme — see open issues) |
| D14 | unknown `/docs/*` → `docs/not-found.tsx`; offline/error via `docs/error.tsx`; fidelity: `/docs/dev-states/d14?state=not-found\|offline\|render-error\|loading` (dev only, `notFound()` in prod) | 91:681 / 91:870 / 91:1016 / 91:1164 | as listed | full shell, message, prefilled search, 3 suggestions, Home + Learn |

Production: pages with `status: draft|review` are hidden (all are draft today), `[!TODO]` removed, and `src/proxy.ts` (waitlist-only mode) still redirects `/docs` to `/` until launch. Not changed.

## 5. Navigation map (from flows.md §4 and the prototype)
| From | Trigger | To | Transition |
|---|---|---|---|
| any | top-bar search, ⌘K, Ctrl K, "/" | D09 overlay (focus in input, page inert) | overlay in, base 180 ease-out |
| D09 | ↑/↓, ↵, ⌘↵, Esc (clear, then close) | active row / page at heading (1.2 s wash) / new tab / close, focus back | instant row; close fast ease-in then content crossfade fast |
| D09 | Ask row | D12 panel in the same overlay (800 wide) | base |
| D12 | citation chip / Back to results / Esc | page at heading / D09 results / close | |
| top bar | Ask the docs | `/docs/ask` (D12) | push |
| top bar | logo / Open app / Sign in | `/docs` / `/home` / `/sign-in` | push |
| D01 | Continue / Learn track / Quick start / jobs / Planned card / What is | D04 / D02 / D06 / D06,D03,D04 / D10 / D07 | push (content crossfade fast) |
| D02 | lesson row (written) | lesson page; Coming soon rows not interactive | push |
| left nav | group header / page | expand-collapse / page (`aria-current` moves) | base / push |
| lesson | Term hover/focus/tap | popover / toggletip; Open in glossary → D08 `#id` | base; first hover 300 ms delay |
| lesson | diagram part click/arrows | part selected + panel swap | fast highlight, base panel crossfade |
| lesson | RoleTab | panel swap, remembered | indicator base, panel fast |
| lesson | Quiz option → Check → Try again / Next question / See results | D05 states | per motion-spec |
| lesson | Next card / Pager / breadcrumbs | next lesson (or D02 for Coming soon) / prev-next / section | push |
| D06 | Done tick / Start over → Clear | progress n+1 / 0 of 6 | fast / base |
| D08 | filter, A–Z letter, Copy link | filtered list / scroll + wash / toast 2 s | fast / slow fade |
| D13 | menu / On this page / Term tap | drawer (modal, scrim) / disclosure / toggletip | slide-in 200 → use slow 240 token |
| D14 | suggestion / Home / Try again | page / D01 / reload | push |

## 6. Motion list (motion-spec.md; tokens only; reduced motion = opacity fade `duration-fast`)
| What | Property | Duration / easing |
|---|---|---|
| Page change in shell | content column opacity 0→1 | fast, out |
| Nav hover, link hover, option hover, row hover | colour / border | fast, out |
| Nav group expand | chevron rotate 90°, children opacity + y −4→0 (grid-rows for height) | base out / fast in |
| Nav current marker, TOC active bar | translate y | base out (jump under reduced) |
| TOC click / A–Z / anchor arrival | jump scroll + accent-subtle wash fades after 600 ms | slow, in |
| Term popover | opacity + scale 0.96→1 + y 4→0 from the term; close fast in | base out; 300 ms first-hover delay, 0 within 400 ms |
| Diagram part select | colours fast; panel text crossfade + y 4→0, height eases | fast / base |
| genealogy path | off-path to fg/muted; path lights in order, 40 ms stagger, ≤ 240 total | slow |
| RoleTabs | indicator translate/resize; panel crossfade | base / fast |
| Quiz | option select fast; check result reveal base; next question opacity + x 8→0 base; progress scaleX slow; no shake | |
| Lesson complete | check stroke draw slow → +120 ms text in base → +120 ms header bar fill slow; focus Next button | ≤ 600 ms total |
| Steps | check draw fast; bar scaleX slow; all done success fill base; Start over fade base | |
| suspect-range | handle drag 1:1 no easing; warning in base; Show a good range slow | |
| Feedback | buttons → thanks crossfade, comment reveal | base |
| ⌘K overlay | scrim fast; panel opacity + scale 0.96→1 + y −8→0; close fast in; rows instant | base |
| Ask streaming | 30 ms/word, block ≤ 1.2 s; chips fade after block | stream |
| Skeleton | show after 150 ms, keep ≥ 300 ms, pulse 1.6 s 1.0↔0.6 (static if reduced) | |
| Progress bars on first view | fill from 0 once per session | slow |
| Never | `transition: all`, width/height/top/left animation, springs, confetti | |

## 7. Assets
- Logo: Signal `ruveqalabs-horizontal-{dark,light}.svg` (already used by the app). Top bar width 108.
- Icons: lucide-react (search, sparkles, info, target, triangle-alert, check, x, circle-check, circle-x, circle, circle-dashed, circle-half → `CircleDashed`/`CircleDot`?, chevrons, external-link, play, thumbs-up/down, rotate-ccw, clock, arrow-right/left, lock, corner-down-left, link, file-search, hash, menu, book-open). Check lucide-react 0.460 names when used; no SVG exports.
- Diagrams and playground figures: hand-built SVG/React from get_design_context per variant (no raster exports).
- TryIt recording poster: none yet (Figma shows a placeholder frame); render the frame with caption, no image, until a recording exists.

## 8. Build order (WIP = 1 per person; Kabir reviews each PR-sized slice)
0. Foundation (Kabir, done): deps, docs.css, loader + remark-docs, mdx-map placeholders, `/docs` skeleton, `/docs/[section]/[slug]`, `/docs/learn`, docs 404, nav entry points.
1. Rohan: progress layer (`progress/store.ts` + seed = canonical learner state) and `content/glossary.ts` (`getGlossaryEntry`, Term id check that throws on unknown id), `content/search-index.ts`. These unblock Nisha.
2. Nisha: primitives (StatusPill, TypePill, ProgressBar, Keycap, CodeChip, Toast) → reading (PageHeader, Breadcrumbs, Callout, Term) → page end (Feedback, NextCard, Pager).
3. Rohan: shell to Figma (top bar, left nav with groups/lessons/status, TOC scroll-spy), D03 composed with Nisha's header/end parts. **First fidelity check: D03.**
4. Nisha: Quiz (D05) → Steps + TryIt (D06) → RoleTabs → Diagram + 8d-steps → genealogy-trace + suspect-range (D04) → ncr-lifecycle (D07) → other diagrams/playgrounds.
5. Rohan: D01, D02 (+states), D08 glossary, D09 search overlay, D14 (404/offline/error/loading), D10 (needs Tara's planned page), D13 floor density + drawer.
6. P2: D11 Academy, D12 Ask (no backend, honest).
7. Fidelity pass every screen + light mode; axe; reduced motion; `npm run build`.

## 9. File ownership (no shared files)
**Nisha** — `frontend/src/features/docs/components/**` (incl. `mdx-map.tsx`, `placeholders.tsx` which she deletes entry by entry) and the `@layer components .docs-prose` block of `src/styles/docs.css` (ask Kabir before touching tokens/utilities above it).

**Rohan** — `frontend/src/app/(docs)/**`, `frontend/src/features/docs/shell/**`, `.../content/**` (loader, remark-docs, sections, types, glossary, search-index), `.../search/**`, `.../ask/**`, `.../progress/**`, `frontend/tests/**` (Playwright), `frontend/src/lib/auth/session.ts`.

**Kabir** — `src/styles/docs.css` tokens/utilities, `src/styles/globals.css`, `package.json`, the two entry points (`src/components/shell/left-rail.tsx`, `src/features/landing/{nav,content}.ts(x)`, `src/app/(preview)/preview/landing/page.tsx`), this folder's plan/decisions.

Contracts between them (Rohan publishes, Nisha consumes; change only by agreement):
```ts
// features/docs/progress/store.ts  (client; localStorage wrapped, never throws)
useLessonStatus(href): "done" | "in-progress" | "not-started";
useQuizResult(quizId): { score: number; total: number; passedOn?: string } | undefined; saveQuizResult(quizId, r);
useStepTicks(stepsId): { ticks: Set<string>; toggle(stepTitle); clear() };
useRole(): [role: string | undefined, setRole];
useStorageAvailable(): boolean;
markComplete(href);
// features/docs/content/glossary.ts  (server)
getGlossaryEntry(id): { id; term; definition: string } | undefined  // throws in build on unknown Term id
// features/docs/content/loader.ts  (server; exists)
listDocs(), getDocMeta(section, slug), getDoc(section, slug) → { meta, content, headings, goal }
```
Canonical seed (brief.md): lessons 4 (5/5), 5, 6, 8 (4/4) done; 7 not started; 9 in progress; Continue → 9; quick start 2 of 6. Dev default = seeded; `?state=no-progress` etc. override.

## 10. Rohan's notes (step ④)
**Fidelity screenshots (Playwright).** `cd frontend && npx playwright test` — uses the installed Google Chrome (`channel: "chrome"`, no browser download), starts `next dev` on `DOCS_PORT` (default 3117) or reuses one already running there, and writes 30 PNGs to `dev/fidelity/code/<screen-id>.png` (D01–D14 incl. states, D13 at 1024 px). Spec: `frontend/tests/fidelity/docs.spec.ts`.

**Swapping parts.** Screens import docs parts only from `src/features/docs/shell/parts.ts`. Already Nisha's: Feedback, Keycap, LessonCard, ProgressBar, SectionCard, StatusPill. Still interim copies (`shell/interim.tsx`, `shell/interim-client.tsx`): Breadcrumbs, PageHeader, Pager, TypePill, formatDate, Toast. When Nisha ships one, change its line in `parts.ts` and delete the interim copy; same names and props.

**Wide figures.** The TOC hides while any `[data-docs-wide]`, `[data-diagram]` or `[data-playground]` element is in view. Wide figures should be `max-w-docs-wide` (1008 px desk) and carry one of those attributes.

**MDX overrides.** `getDoc(section, slug, components?)` merges extra components over `docsMdxComponents`; the glossary page uses it so the first `<Entry>` renders the full filterable list from data (`shell/glossary-list.tsx`).

**Gallery.** Mounted at `/docs/dev/components` (dev only; 404 in production).

**`?state=` per screen (review only; real readers never need them).**
- Any page: `?density=floor` / `?density=desk`, `?search=open&q=…&state=loading|unavailable`, `?nav=open` (floor).
- Progress presets (all pages): `?state=first-visit|no-progress|empty|in-progress|all-done|storage-blocked`. Reads come from the preset, writes stay in memory.
- D01 `/docs`: `loading`, `error`, `first-visit`. D02 `/docs/learn`: `loading`, `all-done`, `storage-blocked`.
- Doc pages: `loading`, `completed`, `feedback-sent`, plus `?toc=open` (floor). D08 glossary: `?q=…`, `?state=link-copied`, `#unknown-id` (missing-anchor note).
- D11 `/docs/academy`: `loading|visitor|error|empty|complete`. D12 `/docs/ask?q=…`: `streaming|answered|not-covered|error|rate-limited` (labelled "Preview · sample answer").
- D14: any unknown `/docs/...` URL (404); `/docs/dev-states/d14?kind=offline|render-error` (dev only).

## 11. Requests (Nisha → Rohan, step ③)
- **R1 · Progress store: done, thanks.** `components/progress-bridge.ts` now re-exports `progress/store.ts`; it adds one derived hook, `useFeedback(href)` (= `useProgress().feedback[href]`). If you'd rather own it, add `useFeedback` to the store and I'll re-export it.
- **R2 · Glossary: done.** `components/glossary-bridge.ts` re-exports `content/glossary.ts#getGlossaryEntry`. `<Term>` imports it lazily (`await import`) because glossary.ts → loader → mdx-map → term → glossary is a cycle; a static import made every MDX component `undefined` in dev ("Expected component `Callout` to be defined"). Please keep loader.ts free of any other import from `components/**` besides mdx-map.
- **R3 · Mount the gallery.** `components/gallery.tsx` exports `ComponentGallery` (server component). Please mount it at `/docs/dev/components`, dev only (`notFound()` when `NODE_ENV === "production"`), inside the normal doc chrome so `.docs-prose` and density apply.
- **R4 · Swap parts.ts lines** to the real files: `Feedback` → `@/features/docs/components/feedback` (same props `{ href, prompt?, forceSent? }`), `LessonCard` → `components/lesson-card`, `SectionCard` → `components/section-card` (same props as the interim copies). Then delete the interim Feedback/LessonCard/SectionCard. The MDX `<Feedback />` tag stays a no-op; the page shell renders it.
- **R5 · Wide figures + TOC.** Diagrams and wide playgrounds carry `data-diagram` / `data-playground` and break out to `w-docs-wide` (1008) at ≥ 1360 px. The TOC lowers its opacity but still paints over the figure's right edge and stays clickable. Please make it `invisible` (or `pointer-events-none` + opacity 0) while a wide figure is in view.
- **R6 · Next card needs `data-docs-next`.** `<Next>` renders `[data-docs-next]`; the Quiz end screen reads its href for the "Next lesson" button. If the pager also renders `data-docs-next`, the first one in the DOM wins, so the pager should not use it.
- **Still interim on your side (not built by me this step):** Breadcrumbs, PageHeader, Pager, TypePill, Toast, formatDate.

### Requests (Rohan → Nisha, feedback round)
- **R7 · Feedback thanks copy.** `saveFeedback` now also POSTs to `/api/docs/feedback` and, when it returns, sets `delivered: "server" | "browser"` on the saved answer (`useFeedback(href)?.delivered`; unset while in flight). The current line "Your comment is kept in this browser; sending it to the docs team comes with sign-in" is no longer true where the database is set up. Suggested: `delivered === "server"` → "Thanks. Your comment was sent to the docs team."; otherwise (local dev, offline, error) keep "Thanks. Your comment is kept in this browser." No props change; `components/feedback.tsx` is yours, so I haven't touched it.
