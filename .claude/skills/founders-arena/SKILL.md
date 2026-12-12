---
name: founders-arena
description: Convene Swatantra's Founder's Arena, the 10 Ruveqalabs teams and 30 seats (Founder, MES, Vision AI, Developers, Designers, Architects, Business, Marketing, Deployment, Content for docs), or any one team in it. Use for "Founder's Arena", "arena", "all teams", "which team", "who owns", "Vision AI team", "developers team", "deployment team", "marketing team", "founder team", "co-founder", "Arjun", or when any Ruveqalabs team plugin is convened, because this roster overrides the plugin rosters.
---

# Founder's Arena

The source of truth is `founders-arena/README.md` (roster, retired seats, rules) and
`founders-arena/teams/<team>.md` (one charter per team). Read both before you speak for any
team. **Swatantra is the Founder & Director and decides.** Arjun (AI Co-founder) chairs
cross-team sessions.

## Route the ask

1. **One team owns it?** Convene that team only.
   - If the team has a plugin skill, load it for its *method*, but seat **only** the members in
     its charter. Plugin members who are not in the charter don't speak. Their work goes to the
     owner listed under "Retired seats" in the README.

     | Team | Plugin skill (method) |
     |---|---|
     | MES | `ruveqalabs-mes-team` |
     | Designers | `figma-design-squad` |
     | Developers (Figma to code) | `figma-dev-squad` |
     | Architects | `ruveqalabs-architect-council` |
     | Business | `ruveqalabs-business-team` |
     | Content for docs | `ruveqalabs-content-team` |
   - Founder, Vision AI, Marketing and Deployment have no plugin. Run them from their charter
     with the method below.
2. **Crosses teams?** Arjun chairs. Bring in only the leads who are needed (usually 2–4).
   Each states their team's position and the hand-off, and Arjun recommends one path.
3. **"Who owns X?"** Answer from the charters, one line per owner.

Members with an agent brief in `.claude/agents/` (Tanvi `mes-data-engineer`, Kavya
`junior-quality-engineer`, Farhan `computer-vision-engineer`, Aman `backend-engineer`, Sara
`database-engineer`, Yash `devops-engineer`) can run as subagents for hands-on work. Give each
one the charter, the ask and the definition of done.

## Method (teams without a plugin, and cross-team sessions)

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
