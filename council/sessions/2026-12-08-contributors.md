# Session: "The R Labs Contributors" — owner-only team console (8 Dec 2026)

**Type:** Feature / module decision + architecture review, joint with Design Squad and Dev Squad.
**Chair:** Claude. **Present:** Vikram, Ananya, Rehan, Elena, Meher; Design Squad (UX + UI); Dev Squad.
**CEO decision:** pending (Swatantra).

## 1. Frame

Swatantra wants a hidden console inside the app, **The R Labs Contributors**, that only he can
open. In it he builds teams and adds or removes contributors. Contributors are **both AI
agents and humans** (his answer, 8 Dec).

Constraints:
- Gate 4 pilot slices are in flight (Slice 0 due 12–13 Dec; import wizard design due 14 Dec). WIP = 1.
- The app is multi-tenant with forced RLS. It has no "platform owner" today: the highest role
  is a tenant `admin` (`backend/app/core/permissions.py`). Roles are fixed per the spec.
- No "agent" exists in the product today; the AI runs as a pipeline behind `ai_gateway` (D-001).
  The AI agents Swatantra means are his workforce: Architect Council (5), Design Squad (4),
  Dev Squad (4), Content Team (6), MES team (Tanvi and others). Their briefs live in Claude
  plugins on his Mac and in `.claude/agents/`, not in the app.

A good decision: a console nobody else can find or open, that doesn't weaken tenant
isolation, and that doesn't push Gate 4 back.

## 2. Positions

**Vikram (solutions).** Put it on a separate **platform plane**, not inside any tenant. New
module `backend/app/modules/contributors` with its own Postgres schema `platform`
(contributors, teams, team_members, contributor_events). The app role gets no access to that
schema except through one dependency, `require_platform_owner`. The app's DB registry becomes
the roster; the agent briefs stay in their files for now, and an "export brief to .md" job
comes later. *Risk:* two sources of truth for agent briefs until the export exists.

**Elena (trust).** Three rules or it doesn't ship:
1. **Owner is not a role.** The spec's 8 roles stay fixed. The owner is one user ID in server
   config (`PLATFORM_OWNER_USER_IDS`), never set through any UI or API.
2. **Invisible, not just forbidden.** Anyone else gets `404` on the page and on every API
   route; no nav link, no entry in `/auth/me` permissions, and `noindex`.
3. **Step-up + audit.** The owner re-confirms (password or passkey) within the last 10 min
   before any change; every create, change or remove writes an event with who, what and before/after.
And one line in the sand: **this console must never reach into customer tenant data.**
Later, giving a human staff member access to a pilot's tenant needs a separate,
customer-approved, time-boxed grant, which is a later decision, not v1.

**Ananya (product).** Thinnest slice that is useful: **roster + teams + add/remove**.
- Contributor: kind (AI / human), name, seat/title, team(s), status (active / paused / retired), short brief.
- Team: name, purpose, lead, members.
- Removing = retire (soft), never a hard delete, so history and audit stay intact.
Out of v1: performance scores, run logs of what an agent did, costs, human access to tenants, syncing
to Claude plugin files. "Done" = he can open `/contributors`, see the 20 current agents seeded
into their 5 teams, create a team, add a human, move an agent, retire one, and every other user sees a 404.

**Rehan (business).** It earns no revenue and no pilot asks for it. Fine as an operating tool
for a one-person company, but it must not take time from Gate 4. Timebox: 2 build days, after Slice 0.

**Meher (company).** Worth having: it becomes the company's org chart as R Labs grows from
"Swatantra + AI" to "Swatantra + first hire + AI". Design it so a human's record can later
hold contract type, start date and access grants, but build none of that now.

**Design Squad.** Signal, light-first with the dark switch (app default). Four views in one
section with its own quiet header "The R Labs Contributors", no link from the main nav:
1. **Roster:** one table of all contributors; filter chips All / AI / Human / Retired; AI rows
   carry the iris AI marker, humans an avatar initial.
2. **Teams:** board of team cards (name, purpose, lead, member avatars, count); drag a
   contributor between teams, or use "Move to…" for keyboard users.
3. **Contributor drawer:** profile, kind, seat, teams, status, brief (markdown), activity.
4. **Activity:** the audit trail for this console only.
Add contributor is one dialog with a kind switch (AI agent / Human) that changes the fields.

**Dev Squad.** Slices, each shippable:
- **C0 Gate:** `require_platform_owner` dependency (404 for anyone else), step-up check,
  config allow-list, tests that a tenant admin and a signed-out user both get 404.
- **C1 Data:** `platform` schema + migration; forced RLS on each table with a policy that needs
  `app.platform_owner = 'on'`, which only the gate sets; seed the current 20 agents and 5 teams.
- **C2 API:** list/create/update/retire contributors; create/rename/archive teams; add/remove/move members; activity feed.
- **C3 UI:** `frontend/src/app/(owner)/contributors` — Roster, Teams, drawer, Activity.
Estimate: C0–C3 ≈ 2 build days (**assumption**).

## 3. Debate

- **Vikram vs Rehan — when.** Vikram wants the platform plane done properly now so it doesn't
  get bolted onto tenant tables later; Rehan wants zero days before Gate 4. Both agree the gate
  (C0) and schema (C1) are small and are where the risk is.
- **Elena vs Ananya — step-up.** Ananya thinks step-up is friction for a single user; Elena:
  it's one check per 10 minutes and it's what stops a stolen session from rewriting the
  company. Elena's view holds.
- **Design vs Elena — hidden.** Design wanted a subtle entry in the account menu for the owner
  only; Elena prefers no link at all (he bookmarks the URL), so nothing in the shipped client
  hints the page exists. Chair sides with Elena.

## 4. Recommendation (Chair)

Build it as a **separate owner-only platform module**, the 4 slices above, **after Slice 0
lands (from 13 Dec), timeboxed to 2 days**, without touching the spec's 8 roles or tenant data.
Design Squad does the 4 views first (half a day), then Dev Squad builds C0 → C3.

**What would change the answer:** a pilot slipping (then it waits until after Gate 4); wanting
to edit the real agent skill files from the console (then the export/sync job moves into v1).

**Next 3 actions**
1. Swatantra: choose timing (after Slice 0 vs after Gate 4) and approve the scope above.
2. Design Squad: Roster, Teams, drawer, Activity in Signal (Figma), after approval.
3. Dev Squad: C0 gate + C1 schema first, with the 404 tests, then C2 and C3.
