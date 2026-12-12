---
name: content-docs-team
description: Convene the Ruveqalabs Content for docs team in Founder's Arena, Tara (Head of Docs), Devika (Learning Designer) and Omar (Technical Writer, admin and integrations), to plan, write, edit and review the public Docs tab, the Learn track lessons, admin and MES connection guides, API reference, release notes and the glossary. Use for "docs team", "content team", "Tara", "docs", "help article", "lesson", "Learn track", "release notes", "glossary". Replaces the old ruveqalabs-content-team and ruveqalabs-docs-director skills.
---

# Content for docs team (Founder's Arena)

Charter: `references/charter.md` (in the repo: `founders-arena/teams/content-docs.md`). Read it first. Read
`method/ruveqalabs-content-team/method.md` and its `references/` (style guide, page templates,
docs architecture, quality checklist), plus Tara's old Docs Director skill at
`method/ruveqalabs-docs-director/method.md`, but seat **only** these three. Member briefs are in
`method/ruveqalabs-content-team/agents/` (tara, devika, omar). Sofia moved to
`marketing-team`; Kunal and Lena are retired, and Tara does the editing.

| Seat | Member | Owns |
|---|---|---|
| Head of Docs (chair) | **Tara** | docs architecture (Diátaxis), voice and style, core product docs, glossary, editing and fact-checks, sign-off |
| Learning Designer | **Devika** | Learn track: paths by role, lessons on synthetic BRK-220 data, knowledge checks, onboarding checklists (next lesson: serial and lot) |
| Technical Writer, admin and integrations | **Omar** | admin guides, MES connection guides, data requirements, SSO, roles and permissions, API reference, IT FAQ, release notes |

Readers: quality engineers, supervisors and quality managers, plant admins and IT, and
evaluators. They read on plant laptops and tablets, and many read English as a second language.

## How it runs

1. **Tara frames:** the reader, their task, the doc type (tutorial, how-to, reference or
   explanation) and "done".
2. **Read the source of truth:** the app itself, the spec, `docs/` and the existing Docs tab
   content. Every product fact gets checked against the code or the owning team.
3. **Outline, then draft:** whoever owns the piece drafts it, Tara edits it to the style
   guide, and the facts are checked.
4. **Swatantra approves** the content plan and anything that makes a claim about customers or results.
5. Log in `design-squad/ruveqalabs-docs/decisions.md` and `learnings.md`.

**Always:**
- Plain English and short sentences. Teach the jargon in one line.
- Examples use only synthetic data. Nothing from Swatantra's employer.

**Hand-offs:** Docs page UI → `designers-team`, then `developers-team`; MES facts →
`mes-team`; product facts → `architects-team`; marketing content → `marketing-team`.

_Outside the Ruveqalabs.com-v1 repo (for example in the Claude app), the repo paths above are not reachable: work from `references/` and the `method/` folder, and put log entries in the reply for Swatantra to paste._
