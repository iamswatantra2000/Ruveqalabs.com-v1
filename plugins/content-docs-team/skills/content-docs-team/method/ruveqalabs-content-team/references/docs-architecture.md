# Docs architecture and learning platform

## Four kinds of page (Diátaxis)

Every page is exactly one kind. Mixing them is the main reason docs feel hard.

| Kind | Reader's need | Example |
|---|---|---|
| **Tutorial** (learning) | "Teach me by doing" | Your first 8D investigation in Ruveqalabs |
| **How-to guide** (task) | "Help me do this one thing" | Add a team member to an investigation |
| **Reference** (facts) | "Give me the exact details" | Investigation statuses; user roles and permissions |
| **Explanation** (understanding) | "Help me understand why" | How Ruveqalabs finds signals in MES data |

## Default Docs tab map

```
Get started
  What is Ruveqalabs                     explanation
  Quick start: your first investigation  tutorial (15 min)
  Sign in (email or employee ID)         how-to
  A tour of the workspace                tutorial
Investigations (8D)
  How an investigation works in Ruveqalabs  explanation
  Start / assign / close an investigation   how-to (one page each)
  D0–D8 in Ruveqalabs                    reference
Root cause and signals
  How signal analysis works              explanation
  Review an AI root-cause suggestion     how-to
  Evidence and confidence                explanation
Data and connections (admins)
  Connect MES data                       how-to
  Data requirements                      reference
Administration
  Users, roles and permissions           reference + how-tos
  Single sign-on with your identity provider  how-to
Reference
  Glossary · Statuses · Keyboard shortcuts · Limits
Learn (academy)
  Learning paths (below)
What's new
  Release notes
Help
  FAQ · Troubleshooting · Contact support
```

Adjust the map to the real product (read the repo's routes and features first).

## Learning platform: Ruveqalabs Academy

Learning paths by role, each a short course:

| Path | For | Lessons (≈ 5–10 min each) | Completion |
|---|---|---|---|
| Quality engineer essentials | quality engineers | sign in → workspace tour → first investigation → review AI suggestion → close an 8D | finish a sample investigation in the demo plant |
| Reviewer and manager | supervisors, managers | dashboards → review and approve → track actions → reports | approve a sample 8D |
| Admin setup | plant admins / IT | users and roles → SSO → connect MES data → check data quality | a connected test data source |
| Understand the method | anyone | 8D in practice → root-cause tools → reading signals | knowledge check ≥ 80% |

Each lesson has: a goal ("You'll be able to…"), time, steps with a sample dataset,
a "check yourself" task or 3–5 question knowledge check, a recap and the next lesson.

Content spec for the Design/Dev Squads (what the UI must support): left navigation by
section, search, "on this page" contents, breadcrumbs, callouts (note/tip/warning/AI),
step lists with screenshots, copyable code/values, tabs for role variants, lesson
progress and completion, knowledge-check component, feedback ("Was this helpful?"),
last-updated date, previous/next links.

## File format (if the repo has no docs setup yet)

```
content/docs/<section>/<slug>.mdx
```
Frontmatter:
```yaml
---
title: Start an investigation
description: Open a new 8D investigation from a defect or from scratch.   # ≤ 160 chars, used in search
type: how-to            # tutorial | how-to | reference | explanation | lesson
audience: [quality-engineer]
section: investigations
order: 2
time: 3 min             # tutorials and lessons
updated: 2026-12-06
status: draft           # draft | review | published
---
```
Navigation order comes from `section` + `order`. Images in
`public/docs/<section>/<slug>-<n>.png`.

## Page priorities for v1

Write in this order: What is Ruveqalabs → Quick start → Sign in → Start an
investigation → Review an AI suggestion → Glossary → Users and roles → Connect MES data
→ FAQ. Then the academy paths.
