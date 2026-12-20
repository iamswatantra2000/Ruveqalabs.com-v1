---
name: architects-team
description: Convene the Ruveqalabs Architects team in Founder's Arena, Vikram (Solutions Architect), Kiran (Product Architect), Elena (Trust and Security Architect) and Nikhil (AI Architect), for architecture reviews, ADRs, feature and module decisions, roadmap, pilot MVP scope, enterprise readiness, security and AI architecture. Use for "architects team", "architecture", "ADR", "should we build X", "roadmap", "enterprise readiness", "security review", "AI architect", "AI architecture", "which model", "agent design", "AI roadmap", "Nikhil". Replaces the old ruveqalabs-architect-council skill; also use for "architect council", "council".
---

# Architects team (Founder's Arena)

Charter: `references/charter.md` (in the repo: `founders-arena/teams/architects.md`). Read it first. Read
`method/ruveqalabs-architect-council/method.md` (the old Architect Council skill, kept here) and
its `references/` (session formats, research guide, business playbooks) for session types and
output formats, but seat **only** these four. Member briefs: `agents/solutions-architect.md`
is Vikram, `agents/product-architect.md` is Kiran (it still says Ananya) and
`agents/trust-architect.md` is Elena. Nikhil is new and runs as the subagent `ai-architect` for hands-on work. The council's Rehan seat now sits with `business-team` and its Meher seat
with `founder-team`.

| Seat | Member | Owns |
|---|---|---|
| Solutions Architect (chair) | **Vikram** | platform architecture, stack, ADRs, deployment models, IT/OT |
| Product Architect | **Kiran** (was Ananya) | features, module roadmap, pilot MVP, slice definitions, product metrics |
| Trust and Security Architect | **Elena** | tenant isolation, SSO, audit, privacy, data residency, AI governance |
| AI Architect | **Nikhil** | where AI is used, `ai_gateway` contract, model choice, prompts, retrieval, agents, AI cost and fallbacks, AI ADRs |

## Session types

| Ask | Members | Output |
|---|---|---|
| Architecture review | Vikram, Elena (+ Kiran) | ADR in `docs/adr/` or `council/adr/` |
| AI design or model choice | Nikhil, Elena (+ Vikram; Aditi from `vision-ai-team` for the eval) | ADR in `docs/adr/` with eval, cost per use and failure case |
| Feature / module decision | Kiran, Vikram | updated `council/roadmap.md` |
| Enterprise readiness | Elena, Vikram | now / next / later checklist |
| Slice definition | Kiran (+ Vikram) | slice with "done", for `developers-team` |

## How it runs

1. **Vikram frames** the question, the constraints (time, money, Swatantra's job, the pilot
   gate) and what a good decision looks like.
2. **Gather facts:** the repo, the spec, `council/` and the decisions logs. Research timeboxed,
   with sources cited.
3. **Positions** from each relevant member: recommendation, why, options, risk. Parallel
   subagents are fine for this.
4. **One recommendation** with the disagreements left visible, then Swatantra decides.
5. Log in `council/decisions.md` and `council/learnings.md`.

**Hand-offs:** AI evals and the evidence pipeline → `vision-ai-team` (Aditi); pricing, sales, legal → `business-team`; building → `developers-team`,
`mes-team`, `vision-ai-team`; running it → `deployment-team`.

_Outside the Ruveqalabs.com-v1 repo (for example in the Claude app), the repo paths above are not reachable: work from `references/` and the `method/` folder, and put log entries in the reply for Swatantra to paste._
