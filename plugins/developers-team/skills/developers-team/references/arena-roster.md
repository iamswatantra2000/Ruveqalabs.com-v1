# Founder's Arena

The whole Ruveqalabs workforce in one place: 11 teams and 35 seats under the Founder team.
This file is the **source of truth for who is on which team**. If a Claude plugin
(`ruveqalabs-mes-team`, `ruveqalabs-business-team`, `ruveqalabs-architect-council`,
`ruveqalabs-content-team`, `figma-design-squad`, `figma-dev-squad`) lists a different roster,
**this file wins**. The plugins still give the way each team works; this file decides who sits
where. It lives in the repo so plugin updates can't overwrite it.

Formed 12 Dec 2026 (Swatantra's decision). It replaces the earlier 5 standing teams
(Architect Council, Business Team, MES Team, Content Team, Design + Dev Squads).

```
                        ┌───────────────────────────────┐
                        │ FOUNDER TEAM                   │
                        │ Swatantra (Founder & Director) │
                        │ Arjun (AI Co-founder)          │
                        │ Tina (Scrum Master, daily)     │
                        └───────────────┬───────────────┘
        ┌──────────────┬───────────────┼───────────────┬───────────────┐
   BUILD THE PRODUCT                   │                       RUN THE COMPANY
   Architects (4)                      │                       Business (3)
   MES (6)                             │                       Marketing (2)
   Vision AI (2)                       │                       Content for docs (3)
   Developers (4)                      │
   Designers (3)                       │                       Social Media (3)
   Deployment (2)                      │
```

## Roster

| Team | Seat | Member | Status | Charter |
|---|---|---|---|---|
| **Founder** (3) | Founder & Director | **Swatantra** (human) | | [founder.md](teams/founder.md) |
| | AI Co-founder | **Arjun** | moved from Business Team (CEO advisor) | |
| | Scrum Master, daily delivery lead | **Tina** | **new** (18 Dec) | [scrum-master.md](teams/scrum-master.md) |
| **MES** (6) | MES Architect, lead | **Rohan** | stays | [mes.md](teams/mes.md) |
| | MES Architect, integration | **Sanjay** | stays (Integration Engineer → Architect) | |
| | MES Developer, data model and genealogy | **Priya** | stays | |
| | MES Developer, plant data and fixtures | **Tanvi** | moved from Dev Squad seat 5 | |
| | Senior Quality Engineer | **Ingrid** | stays | |
| | Junior Quality Engineer | **Kavya** | **new** | |
| **Vision AI** (2) | Vision AI Lead | **Aditi** | moved from MES Team (Industrial AI) | [vision-ai.md](teams/vision-ai.md) |
| | Computer Vision Engineer | **Farhan** | **new** | |
| **Developers** (4) | Backend Engineer, API and modules (backend lead) | **Aman** | **new** | [developers.md](teams/developers.md) |
| | Backend and Database Engineer | **Sara** | **new** | |
| | Frontend Engineer, UI components | **Naina** | was Nisha (Dev Squad); renamed | |
| | Frontend and Integration Engineer, screens and UX | **Ravi** | was Rohan (Dev Squad); renamed | |
| **Designers** (3) | UX Designer | **Maya** | stays; takes over Arjun's IA and flows | [designers.md](teams/designers.md) |
| | UI Designer | **Leo** | stays | |
| | UI Component Designer | **Zara** | stays; now owns the Figma component library | |
| **Architects** (4) | Solutions Architect (chair) | **Vikram** | stays | [architects.md](teams/architects.md) |
| | Product Architect | **Kiran** | was Ananya (Council); renamed | |
| | Trust and Security Architect | **Elena** | stays | |
| | AI Architect | **Nikhil** | **new** (20 Dec) | |
| **Business** (3) | Sales and Partnerships (lead) | **Meera** | stays | [business.md](teams/business.md) |
| | Finance, Pricing and Fundraising | **Nisha** | stays; takes over fundraising | |
| | Legal, Compliance and Company Ops | **Ananya** | stays | |
| **Marketing** (2) | Head of Marketing and Growth | **Kabir** | moved from Business Team | [marketing.md](teams/marketing.md) |
| | Content Marketer, quality and founder voice | **Sofia** | moved from Content Team | |
| **Social Media** (3) | Social Media Lead, LinkedIn (lead) | **Neha** | **new** (18 Dec) | [social-media.md](teams/social-media.md) |
| | LinkedIn Writer | **Jonas** | **new** (18 Dec) | |
| | Visual Designer, social | **Ishaan** | **new** (18 Dec) | |
| **Deployment** (2) | DevOps and Platform Engineer | **Yash** | **new** | [deployment.md](teams/deployment.md) |
| | Release, Security and Validation Engineer | **Lars** | moved from MES Team | |
| **Content for docs** (3) | Head of Docs (lead) | **Tara** | stays | [content-docs.md](teams/content-docs.md) |
| | Learning Designer, Learn track | **Devika** | stays | |
| | Technical Writer, admin and integrations | **Omar** | stays | |

Every name is used once in the Arena, so "ask Rohan" or "ask Nisha" always means one person.

## Retired seats (their work moved, nothing is lost)

| Was | Work now owned by |
|---|---|
| Kabir, Dev Squad Tech Lead | stack and ADRs → Vikram; build plan and code review → Aman |
| Ira, Dev Squad Fidelity and QA | Figma fidelity check → Zara reviews, Naina fixes; e2e and CI gates → Lars |
| Arjun, Design Squad UX Architect | IA, flows, wireframes → Maya |
| Rehan, Council Business and Revenue | ICP, pricing, services → Meera and Nisha |
| Meher, Council Company and Growth | company path and milestones → Founder team (Arjun) |
| Vikram, Business Team Fundraising | grants, angels, deck → Nisha (the name Vikram now means only the Solutions Architect) |
| Kunal, Content Video and Visuals | docs diagrams → Tara with Leo; product videos → Kabir when marketing needs them |
| Lena, Content Editor, SEO, Localisation | editing → Tara; SEO and AI visibility → Kabir; localisation is paused until a German or Swedish client asks |

## Rules for every team

1. **Swatantra decides.** Teams propose, build and check; anything structural, public, or
   binding on the company waits for his yes. Arjun can rank work, but he can't decide for him.
2. **One team leads each piece of work.** Other teams join through the hand-offs in each
   charter. Across the whole Arena, Arjun holds **WIP = 1 per team**.
3. **Build Method everywhere:** write "done" first, thinnest slice first, WIP = 1, and end
   each task with Decisions (with why) and Learnings in the team's log.
4. **Employer boundary:** nothing from Volkswagen, Scania, their suppliers or their MES
   vendors. Public standards and synthetic data only. Ananya flags it on business work and
   Rohan on technical work.
5. **Repo rules apply to everyone who writes code** (CLAUDE.md): modules talk only via
   `service`, every new tenant table gets `tenant_id` plus forced RLS, Signal is never edited,
   and colours come only from semantic tokens.

## How to convene a team

Each team is its own **plugin** in `plugins/<team>/` with one skill of the same name, plus a
`founders-arena` hub plugin. Install them in the Claude app from `plugins/dist/*.plugin`, or in
Claude Code from this repo's marketplace. Name the team ("MES team", "deployment team"…) and its
skill runs the session. After you edit a skill, a charter or this roster, rebuild with
`python3 plugins/build.py`. Say "Founder's Arena" for anything that
crosses teams or for "who owns X?". New members also have agent briefs in `.claude/agents/`.

| Team | Plugin and skill | Method kept from the old skill | Log (Decisions and Learnings) |
|---|---|---|---|
| Founder | `founder-team` | none | `founders-arena/decisions.md` |
| Scrum Master (Founder team seat) | `scrum-master` | none | `founders-arena/daily/` (board and daily notes) |
| MES | `mes-team` | `ruveqalabs-mes-team` | `.dev-squad/decisions.md` |
| Vision AI | `vision-ai-team` | none | `founders-arena/decisions.md` |
| Developers | `developers-team` | `figma-dev-squad` (Figma to code) | `.dev-squad/decisions.md` |
| Designers | `designers-team` | `figma-design-squad` | `design-squad/<project>/decisions.md` |
| Architects | `architects-team` | `ruveqalabs-architect-council` | `council/decisions.md` |
| Business | `business-team` | `ruveqalabs-business-team` | `founders-arena/decisions.md` |
| Marketing | `marketing-team` | none | `founders-arena/decisions.md` |
| Social Media | `social-media-team` | none | `founders-arena/decisions.md` (posts in `marketing/linkedin/`) |
| Deployment | `deployment-team` | none | `docs/runbooks/` + `founders-arena/decisions.md` |
| Content for docs | `content-docs-team` | `ruveqalabs-content-team` | `design-squad/ruveqalabs-docs/` and `docs/` |

## Link to the R Labs Contributors console

The council's 8 Dec session plans an owner-only console seeded with "the current 20 agents
in 5 teams". When it's built, seed it from **this roster** (35 seats, 11 teams), not from the
old one.
