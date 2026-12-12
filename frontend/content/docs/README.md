# Docs tab content

User-facing documentation for the Ruveqalabs **Docs** tab. Content only: the Docs tab's
layout and rendering are built by the Dev Squad from this folder. Engineering docs (ADRs,
runbooks) live in `/docs`, not here.

Structure and page plan: `STRUCTURE.md` (Docs v2, 2026-12-12). It replaces the 2026-12-06
Claude Doc content plan.

## Layout

```
content/docs/
  <section>/<slug>.mdx     one page each; URL is /docs/<section>/<slug>
  decisions.md             why the docs are shaped the way they are (not a page)
  learnings.md             what we learned while writing them (not a page)
```

Only `.mdx` files are pages. Images go in `frontend/public/docs/<section>/<slug>-<n>.png`.

### Sections (Docs v2, approved 2026-12-12; full plan in `STRUCTURE.md`)

| Folder | Section | Groups (frontmatter `group`) |
| --- | --- | --- |
| `product` | Ruveqalabs docs | `get-started`, `ncrs`, `8d-investigations`, `trace-and-containment`, `data-and-imports`, `administration`, `security-and-trust`, `roadmap`, `reference` |
| `quality` | Quality intelligence | `quality-basics`, `quality-control-tools`, `statistics`, `problem-solving`, `prevention`, `standards`, `quality-intelligence` |
| `mes` | MES intelligence | `mes-fundamentals`, `production-data`, `traceability`, `getting-data-out`, `mes-data-in-ruveqalabs` |

The code copy of this table is `src/features/docs/content/sections.ts`. A group shows in the nav only once it has a published page.

## Frontmatter

```yaml
---
title: Raise an NCR
description: Log a defect or customer complaint so Ruveqalabs can start investigating it.  # ≤ 160 chars, used in search
type: how-to            # tutorial | how-to | reference | explanation | release-note
audience: [quality-engineer]   # quality-engineer | quality-head | supervisor | admin | evaluator | everyone
section: product
group: ncrs
order: 2                # position inside the group
time: 3 min             # reading time, optional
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

## Components

Docs are simple pages: no quizzes, tick-off steps, playgrounds, progress or Academy
(decision 2026-12-12). Steps are a plain numbered list or `### 1. …` headings. These MDX
components remain; spec in `components.md`:

| Component | What it does |
| --- | --- |
| `<Term id="ncr">NCR</Term>` | Shows the glossary definition on hover or tap. Use on the first use of a term. |
| `<Diagram name="…">` with `<Part>` | One of our own diagrams (8D, fishbone, ISA-95, genealogy, NCR lifecycle); the part text is readable below it. |
| `<Feedback />` | "Was this page helpful?"; added to every page automatically. |

## Images

Concept pages use real images (photos, charts) from the web. Only public-domain or openly
licensed images (Wikimedia Commons CC0 / CC BY / CC BY-SA, US government sources such as
NIST). Never vendor, blog or stock images, and nothing from Swatantra's employer, its suppliers
or MES vendors. Download the file into `frontend/public/docs/<section>/<slug>-<n>.<ext>`
(never hotlink), write alt text that says what it shows, and credit it in the caption and in
`image-credits.md`:

```md
![Control chart with one point above the upper control limit](/docs/quality/spc-1.png)
*Control chart. Image: Author, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via Wikimedia Commons.*
```

## Rules

- Voice and checklist: the `ruveqalabs-docs-director` skill (style guide, templates, quality checklist).
- UI labels in **bold**, exactly as in the app. Until a screen is built, the label comes from the spec and the step carries a `[!TODO] Confirm`.
- One page = one type. Product facts from the spec and code; domain facts cited under **Further reading**.
- Outside the components above, write plain Markdown: no raw `<` or `{` in text (MDX reads them as JSX).
