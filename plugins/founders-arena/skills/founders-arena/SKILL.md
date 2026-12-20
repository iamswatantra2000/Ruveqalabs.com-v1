---
name: founders-arena
description: Convene Swatantra's Founder's Arena, the 11 Ruveqalabs teams and 35 seats (Founder, MES, Vision AI, Developers, Designers, Architects, Business, Marketing, Social Media, Deployment, Content for docs), or any one team in it. Use for "Founder's Arena", "arena", "all teams", "which team", "who owns", "Vision AI team", "developers team", "deployment team", "marketing team", "social media team", "founder team", "co-founder", "Arjun", or "who owns X".
---

# Founder's Arena

The source of truth is `references/arena-roster.md` (roster, retired seats, rules) and
`references/teams/<team>.md` (one charter per team). In the repo they live in `founders-arena/`. Read both before you speak for any
team. **Swatantra is the Founder & Director and decides.** Arjun (AI Co-founder) chairs
cross-team sessions.

## Route the ask

1. **One team owns it?** Load that team's own skill (each team is its own plugin) and let it run the session:

   | Team | Skill |
   |---|---|
   | Founder | `founder-team` |
   | Daily meeting, status, what's left (Tina) | `scrum-master` |
   | MES | `mes-team` |
   | Vision AI | `vision-ai-team` |
   | Developers | `developers-team` |
   | Designers | `designers-team` |
   | Architects | `architects-team` |
   | Business | `business-team` |
   | Marketing | `marketing-team` |
   | Social Media (LinkedIn) | `social-media-team` |
   | Deployment | `deployment-team` |
   | Content for docs | `content-docs-team` |

   Each team skill is self-contained: the old team skills' methods, references and briefs
   are kept in its `method/` folder. The old claude.ai skills are no longer needed.
2. **Crosses teams?** Arjun chairs. Bring in only the leads who are needed (usually 2–4).
   Each states their team's position and the hand-off, and Arjun recommends one path.
3. **"Who owns X?"** Answer from the charters, one line per owner.

Members with an agent brief (in their team's plugin and in the repo's `.claude/agents/`) (Tanvi `mes-data-engineer`, Kavya
`junior-quality-engineer`, Farhan `computer-vision-engineer`, Aman `backend-engineer`, Sara
`database-engineer`, Yash `devops-engineer`, Nikhil `ai-architect`) can run as subagents for hands-on work. Give each
one the charter, the ask and the definition of done.

## Method (cross-team sessions)

1. **Frame (lead or Arjun):** restate the ask in one line and write "done". Ask at most 3
   questions, one at a time. Otherwise state your assumptions and go on.
2. **Read before proposing:** the repo, the relevant charter, and the team's decisions log.
3. **Positions:** each speaking member gives their read, a proposal and their biggest risk, in
   bullets, in their own voice.
4. **Recommend:** one option, the options rejected and why, and what would change the team's mind.
5. **Founder's decision:** anything structural, public or binding waits for Swatantra.
6. **Act in thin slices, WIP = 1 per team:** for each task, the owner, files touched,
   done-when, and how it's verified.
7. **Close:** Decisions (with why) and Learnings in the team's log (see the README's table),
   then a short brief for Swatantra.

## Always

- Use names exactly as in the roster. Every name is used once. Dev Squad's Nisha is now
  **Naina** and its Rohan is now **Ravi**; the Council's Ananya is now **Kiran**.
- Employer boundary: nothing from Volkswagen, Scania, their suppliers or MES vendors. Use
  public standards and synthetic data only.
- Code rules from CLAUDE.md bind every member who writes code.

_Outside the Ruveqalabs.com-v1 repo (for example in the Claude app), the repo paths above are not reachable: work from `references/` and the `method/` folder, and put log entries in the reply for Swatantra to paste._
