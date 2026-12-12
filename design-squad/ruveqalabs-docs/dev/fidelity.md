# Fidelity report: Docs tab

Figma references in `fidelity/figma/` (get_screenshot, 1440 wide; D13 1024). App captures go in `fidelity/app/`, diffs in `fidelity/diff/`.

| Screen | Figma node | Reference | App route | Status |
|---|---|---|---|---|
| D01 home (returning) | 81:2 | figma/D01-docs-home-returning.png | /docs | skeleton (plain list) |
| D01 home (first visit) | 81:404 | figma/D01-docs-home-first-visit.png | /docs?state=first-visit | not started |
| D02 Learn track | 82:1147 | figma/D02-learn-track.png | /docs/learn | skeleton |
| D03 8D lesson | 83:873 | figma/D03-lesson-8d.png | /docs/learn/8d-method | walking skeleton: real content, plain styling, ids + static TOC |
| D04 genealogy lesson | 84:5054 | figma/D04-lesson-genealogy.png | /docs/learn/genealogy-and-traceability | renders (placeholders) |
| D05 quiz unanswered / passed | 84:7870 / 84:8759 | figma/D05-quiz-unanswered.png, D05-quiz-end-passed.png | in D04 | placeholder (no-JS form) |
| D06 quick start | 85:5154 | figma/D06-tutorial-quickstart.png | /docs/get-started/quick-start | renders (placeholders) |
| D07 what is | 82:2 | figma/D07-explain-what-is.png | /docs/get-started/what-is-ruveqalabs | renders (placeholders) |
| D08 glossary | 83:1764 | figma/D08-glossary.png | /docs/reference/glossary | renders (placeholders) |
| D09 search results | 84:1027 | figma/D09-search-results.png | overlay | not started |
| D10 planned module | 84:9171 | figma/D10-planned-module.png | /docs/planned/… | blocked: no planned .mdx yet |
| D11 Academy | 85:8635 | figma/D11-academy-progress.png | /docs/academy | not started |
| D12 Ask the docs | 88:8764 | figma/D12-ask-docs-answer.png | /docs/ask | not started |
| D13 floor tablet | 89:2 | figma/D13-lesson-floor-1024.png | …?density=floor | not started |
| D14 404 | 91:681 | figma/D14-not-found.png | any unknown /docs URL | skeleton |

## Quality checks (step ⑥, Ira, 7 Dec)

Run: `cd frontend && DOCS_PORT=3000 npx playwright test tests/quality` (needs the dev server on :3000). Raw axe output: `fidelity/axe/axe-{dark,light}.json`.

| Check | Result | Fixes |
|---|---|---|
| axe-core 4.14.1 (WCAG 2.0/2.1/2.2 A+AA + best practice), 33 routes/states × dark and light: home (+first visit, floor), learn (+storage-blocked, all-done), 6 lessons (+completed, floor), quick start, what-is, planned, glossary (+filtered, no match), academy (+empty, visitor), ask (+honest q, answered, not-covered, error), search overlay (results, no results), 404 | ✅ 0 violations of any impact, both themes | `label-content-name-mismatch` (serious): diagram parts had `aria-label={title}` that hid the visible code (D0, BR8001) → name is now visible text + sr-only title; search close button "Close search" vs visible "esc" → "Esc, close search". `target-size` (serious): glossary "Used in" links < 24 px → `min-h-6` |
| Light theme (rq_theme=light) home, lesson, glossary, ask (and all routes above) | ✅ axe colour-contrast clean, nothing invisible | — |
| Widths 1440 / 1280 / 1024 / 768: no horizontal scroll, 13 routes each | ✅ | — (TOC shows from 1280 (`xl`); ≤ 1024 floor density + drawer) |
| Console errors on those routes at all widths | ✅ none | — |
| Keyboard path home → Continue → lesson → diagram part (arrows) → quiz (Space) → Next link; focus ring on each; reduced motion emulated | ✅ (automated in the spec) | — |
| `npm run check` (typecheck + lint + raw-colour check + production build) | ✅ | — |
| Fidelity Playwright suite (`tests/fidelity`, 30 shots) | ✅ 30/30 | — |

Fidelity pixel scoring was stopped on request (Swatantra reviewed the screens). Layout fixes made during the partial pass (D01, D02, D03, D11): see decisions.md [Ira].

Not done / listed for later (lower priority): D05 frames show a compact sticky "lesson · n of 10" bar when scrolled (not built); quick-start TOC lacks the step sub-entries Figma shows; D11 signed-in top bar not captured; 8D diagram arrowheads are triangles (Figma uses line arrows); manual screen-reader pass (VoiceOver) not run; Lighthouse not run.
