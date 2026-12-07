# Docs tab content

User-facing documentation for the Ruveqalabs **Docs** tab. Content only: the Docs tab's
layout and rendering are built by the Dev Squad from this folder. Engineering docs (ADRs,
runbooks) live in `/docs`, not here.

Plan and page list: Claude Doc "Ruveqalabs Docs tab — content plan"
(https://claude.ai/artifact/Vh14rf66Zh3V3aztGBboqX).

## Layout

```
content/docs/
  <section>/<slug>.mdx     one page each; URL is /docs/<section>/<slug>
  decisions.md             why the docs are shaped the way they are (not a page)
  learnings.md             what we learned while writing them (not a page)
```

Only `.mdx` files are pages. Images go in `frontend/public/docs/<section>/<slug>-<n>.png`.

### Sections (left navigation order)

| Folder | Nav label | Group |
| --- | --- | --- |
| `get-started` | Get started | Start here |
| `learn` | Learn quality and MES | Start here |
| `academy` | Academy | Start here |
| `ncrs-and-8ds` | NCRs and 8Ds | Using Ruveqalabs today |
| `data-and-imports` | Data and imports | Using Ruveqalabs today |
| `documents` | Documents | Using Ruveqalabs today |
| `floor-tablet` | Floor tablet | Using Ruveqalabs today |
| `administration` | Administration | Using Ruveqalabs today |
| `audit-and-trust` | Audit and trust | Using Ruveqalabs today |
| `planned` | Planned | Planned (one overview page per sub-application) |
| `reference` | Reference | Look things up |
| `whats-new` | What's new | Look things up |
| `help` | Help | Look things up |

## Frontmatter

```yaml
---
title: Raise an NCR
description: Log a defect or customer complaint so Ruveqalabs can start investigating it.  # ≤ 160 chars, used in search
type: how-to            # tutorial | how-to | reference | explanation | lesson | release-note
audience: [quality-engineer]   # quality-engineer | quality-head | supervisor | admin | evaluator | everyone
section: ncrs-and-8ds
order: 2                # position inside the section
time: 3 min             # tutorials and lessons only
updated: 2026-12-06
status: draft           # draft | review | published — only published pages are shown
---
```

## Callouts

Written as GitHub-style blockquotes; the renderer turns them into Signal callouts.
At most three visible callouts per page (`[!TODO]` doesn't count; it never ships).

| Syntax | Use for | Signal style |
| --- | --- | --- |
| `> [!NOTE]` | useful extra | neutral |
| `> [!TIP]` | a faster way or next step | accent |
| `> [!WARNING]` | risk of losing work or a wrong result | warning |
| `> [!AI]` | what the AI does and what the person decides | iris (AI only) |
| `> [!TODO] Confirm: …` | unverified fact; **must be gone before `status: published`** | hidden in production, shown in dev |

## Interactive components

The Docs tab is meant to be used, not only read. Pages use these MDX components; the Dev
Squad builds them with Signal components. Each one must still make sense if JavaScript
fails (the text inside is readable on its own). Spec for each: `components.md`.

| Component | What the visitor does | Use on |
| --- | --- | --- |
| `<Term id="ncr">NCR</Term>` | Hovers or taps a term to see its glossary definition | Every page, first use of a term |
| `<Quiz>` with `<Question>` and `<Option correct>` | Answers 3–5 questions, sees right or wrong and why | Lessons, end of tutorials |
| `<Steps>` with `<Step title="…">` | Ticks each step as done; progress is remembered | Tutorials, how-tos |
| `<TryIt href="/demo/…">` | Opens the same screen in the demo plant (fake data) | Tutorials, how-tos |
| `<RoleTabs>` with `<Role name="…">` | Picks their role and sees only their version | Pages that differ by role |
| `<Diagram name="…">` | Clicks parts of a diagram (for example each 8D step) to read about it | Explanations, lessons |
| `<Playground name="…">` | Changes numbers and sees the result (OEE, Cpk, control-chart rules) | Learn lessons |
| `<Feedback />` | Answers "Was this page helpful?" and can leave a comment | Added to every page automatically |
| `<Next href="…">` | Goes to the next lesson or task; marks this one complete | Tutorials, lessons |

Visitors who aren't signed in get every component; their progress is kept in their
browser. Signed-in users' progress is saved to their account.

## Rules

- Voice and checklist: the `ruveqalabs-docs-director` skill (style guide, templates, quality checklist).
- UI labels in **bold**, exactly as in the app. Until a screen is built, the label comes from the spec and the step carries a `[!TODO] Confirm`.
- One page = one type. Product facts from the spec and code; domain facts cited under **Further reading**.
- Outside the components above, write plain Markdown: no raw `<` or `{` in text (MDX reads them as JSX).
