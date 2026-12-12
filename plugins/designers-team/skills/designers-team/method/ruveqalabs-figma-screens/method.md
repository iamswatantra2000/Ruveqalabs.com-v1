---
name: "ruveqalabs-figma-screens"
description: "Design Ruveqalabs screens in Figma as hi-fi frames with clickable prototype flows, after researching current design trends on the web and following the Signal design system."
---

# Ruveqalabs · Figma screens + prototype flows

Use this skill whenever Swatantra asks for Ruveqalabs screens, flows or prototypes **in Figma** ("design the X screen in Figma", "prototype the 8D flow", "make the import wizard clickable", "Figma screens for Ruveqalabs"). It produces hi-fi frames, every required state, and **wired prototype flows**, built on the Signal design system.

It stacks with two other skills:
- `ruveqalabs-design-agent` — the design process, persona, critique rubric and output format. Follow it.
- `ruveqalabs-signal-design-system` — tokens, type, components, AI patterns, checklist. **Load it first; it is the visual source of truth.** Where this skill and Signal disagree, Signal wins.

## 0. Define done (before anything else)

State in one block, then confirm with Swatantra only if something is genuinely ambiguous (ask **one** question at a time, max 3):
- Mode (Screen / Flow / Prototype), persona, device(s), theme(s).
- Screens in scope (by ID from the inventory in section 3) and the flow(s) to wire.
- 3–5 checkable "done when" criteria, e.g. "QE can go NCR → Investigation → 8D editor → Submit in the prototype with no dead ends."

This lives in his Build Method, macro step 4 (design UX/UI flows): thinnest working slice first (one flow, happy path, both themes), then states, then secondary flows.

## 1. Load the Ruveqalabs context

Read what exists before designing; never invent product facts.
1. The doc **"Ruveqalabs Platform — Product & Flow Documentation"** (Claude Doc). Read the relevant tabs with the docs tools: *Application workflow* (roles, flows A–H, standard flow, permissions, notifications), *Define phase* (stories, business rules, acceptance criteria), *Design phase* (screen inventory S01–S17, screen specs, UI states, wireframes, state machine), *Design system* (Signal). If you can't find it, ask for the link.
2. The `ruveqalabs-signal-design-system` skill (tokens, components, checklist).
3. If the repo `~/Desktop/Ruveqalabs` is reachable and the task is a handoff or redesign of an existing screen, read the frontend's components and theme config (read-only).

Key rules to carry into every screen: standard fixed roles; AI drafts, humans decide; every AI claim cited; containment before 8D submit; author can't approve; quality head approves/closes; status path Draft → Investigating → Contained → 8D in review → Actions open → Verifying → Closed.

## 2. Research current designs on the web (every time, before designing)

Before designing any new screen, spend a short, timeboxed research pass (about 6–10 searches, ~10 minutes) so the work reflects the latest product-design practice.

**Search for:**
- The screen's pattern itself: e.g. "AI agent progress UI pattern", "evidence panel citations UI", "data table design 2026", "command palette design", "import wizard column mapping UX", "kanban CAPA board UI".
- Current B2B / AI-native product design direction: recent posts from product teams known for craft (developer tools, analytics, issue trackers), design-system releases and changelogs, and current accessibility guidance (WCAG 2.2).
- Industrial/MES/QMS dashboards for domain conventions (control charts, SPC, OEE, 8D reports).
- Figma community files or design-system docs for the component type (for structure, not visuals).

**How to use what you find:**
- Use WebSearch, then WebFetch the 3–5 most useful pages; snippets alone aren't sources.
- Extract **principles and patterns** (layout ideas, interaction details, state handling, density tricks). **Never copy** another product's screens, brand, logo, illustrations or distinctive visual identity, and never import their assets.
- Filter everything through Signal: research can change layout and interaction, never the tokens, Iris-for-AI rule, or status-colour rule.
- Write a **Research notes** frame in Figma (and 5–8 bullets in your reply): pattern → source link → what we adopt → what we reject and why.
- If web search is unavailable, say so in one line and proceed from Signal and the doc.

## 3. Screen inventory and standard flows (from the Design phase tab)

| ID | Screen | Roles |
|---|---|---|
| S01 | Sign in / accept invite | All |
| S02 | Home (role-based) | All |
| S03 | Setup checklist | Admin |
| S04 | Master data | Admin |
| S05 | Users and roles | Admin |
| S06 | Import wizard (Upload → Map → Validate → Confirm) | Admin, QE |
| S07 | Documents library | QE |
| S08 | NCR list | QE, quality head |
| S09 | New NCR form | QE |
| S10 | Investigation (range, factors, changes, similar cases, PFMEA) | QE |
| S11 | 8D editor (D1–D8, AI draft sentences, evidence panel) | QE |
| S12 | 8D review (approve / return) | Quality head |
| S13 | CAPA board | QE, action owners |
| S14 | Ask the MES | All |
| S15 | Record history (panel) | All |
| S16 | Notifications (panel) | All |
| S17 | 8D PDF preview (output) | All |

**Prototype flows to wire (each a Figma flow starting point):**
- **F0 First-time setup (Admin):** S01 → S03 → S04 → S05 → S06 (4 steps) → S02.
- **F1 Import data:** S02 → S06 Upload → Map → Validate (show amber + red) → Confirm → S02 with toast "Data ready".
- **F2 Complaint to 8D (flagship, QE):** S02 → S09 → S10 (agent-progress state) → S10 (results) → Confirm range + block → S11 (D2) → S11 (D4 hypotheses, evidence drawer open) → accept sentences → Submit for review → toast.
- **F3 Review (Quality head):** S02 ("waiting for approval") → S12 → Approve → S13; alt path Return with comment → S10.
- **F4 CAPA to close:** S13 → task detail → mark done → Verifying → attach evidence → Close NCR (quality head) → S17.
- **F5 Ask the MES:** any screen → ⌘K overlay → S14 answer (table + genealogy) → Pin to NCR.

## 4. Figma workflow (mandatory order)

The Figma MCP tools are deferred: load them in **one** ToolSearch call.

1. Ask once: existing Ruveqalabs Figma file link, or create a new file? New → load skill `figma:figma-create-new-file`, then `create_new_file`.
2. `create_session` with the fileKey before any other file tool; reuse the sessionId for every later call.
3. **Before every `use_figma` call, load `figma:figma-use`.** For full screens also load `figma:figma-generate-design`; for variables/components `figma:figma-generate-library`; for FigJam flow maps `figma:figma-generate-diagram` before `generate_diagram`.
4. `search_design_system` / `get_variable_defs` first. If Signal variables/components don't exist in the file yet, create them **once** (section 5) before any screen. Never hard-code a hex that a variable covers.
5. If a Figma tool result needed correcting, call `send_feedback`, then continue.

### File structure

- Page `00 · Cover & research` — cover, done criteria sticky, Research notes frame.
- Page `01 · Signal foundations` — variables preview, type styles, effect styles (if not already in a library).
- Page `02 · Components` — Signal components with variants (section 5).
- One page per flow: `F2 · Complaint to 8D`, etc. Frames left → right in flow order, 160 px gaps; states stacked below their screen.
- Page `99 · Flow map` — FigJam-style overview of flows (or a FigJam file via `generate_diagram`).

### Frames

- Desktop 1440×900 (main), tablet 1024×768 (floor mode for line leads/supervisors), phone 390×844 (plant head brief, approvals).
- Dark and light variants for app screens: same frame duplicated with the variable mode switched (`Semantic` collection → Dark / Light), not recoloured by hand.
- Names: `F2/03 S10 Investigation · results · dark`. Layers: `Shell/TopBar`, `8D/Hypothesis/Card`, etc.
- Auto-layout everywhere; 8-pt spacing; text styles from Signal; tabular numbers on.

## 5. Signal in Figma (create once, reuse)

- Variable collections: `Primitives` (graphite, cobalt, glow, iris, green, amber, red, blue ramps), `Semantic` with modes **Light / Dark / Floor** (bg, border, fg, accent, success, warning, danger, info, ai — values from the Signal skill), `Space` (4–64), `Radius` (6/8/12/14/full).
- Text styles: Display, Title 1–3, Body, Body small, Caption, Label, Mono ID; wordmark kept as a component (`Brand/Wordmark`, Helvetica Neue Bold + Thin).
- Effect styles: `Elevation/Toast`, `Elevation/Overlay`.
- Components with variants: Button (primary/secondary/ghost/danger/AI × 32/36/48 × default/hover/pressed/focus/disabled), StatusChip, AIChip, CitationChip, Input (default/focus/error/disabled), DraftBlock (draft/accepted), HypothesisCard (high/medium/low), AgentProgress (running/done/failed), DataTable row, KPI strip, EvidenceDrawer, CommandBar, Toast, EmptyState, Stepper8D row (done/active/todo), Shell (TopBar, LeftRail).

## 6. Every screen: required states

For each screen in scope design: default, empty, loading / agent-working, partial, error, **low-confidence AI**, **no-permission** (role can't act: explain who can), and AI-unavailable (findings shown, drafting paused). Put states under the main frame, labelled.

## 7. Wiring the prototype

Use `use_figma` (Plugin API) after loading `figma:figma-use`:

- On each interactive element set reactions, e.g. `await node.setReactionsAsync([{ trigger: { type: 'ON_CLICK' }, actions: [{ type: 'NODE', destinationId: target.id, navigation: 'NAVIGATE', transition: { type: 'SMART_ANIMATE', easing: { type: 'EASE_OUT' }, duration: 0.2 }, preserveScrollPosition: false }] }])`.
- Overlays (⌘K command bar, evidence drawer, notifications, history panel): `navigation: 'OVERLAY'` with the overlay frame's overlay settings (position center or right, close on click outside).
- Back/close: `{ type: 'BACK' }` or `CLOSE` for overlays.
- Agent progress: an `AFTER_TIMEOUT` trigger (about 1.5 s) from the "running" frame to the "results" frame, so the prototype shows the progress state.
- Hover/press on primary controls via component interactive variants (`ON_HOVER` / `ON_PRESS` → `CHANGE_TO`).
- Add a flow starting point per flow on its page: `page.flowStartingPoints = [{ nodeId: firstFrame.id, name: 'F2 · Complaint to 8D' }]`.
- Motion follows Signal: 120–240 ms ease-out; Smart Animate only between frames that share layer names.
- No dead ends: every frame has a way forward or back. Check this by walking each flow's reactions list.

## 8. Quality gate (before you report)

1. `get_screenshot` of every new frame and actually look: overflow, wrapping buttons/chips, alignment, contrast, empty areas. Fix first.
2. Run the Signal generation checklist.
3. Score with the design-agent critique rubric (8 areas, 1–5); fix anything below 4.
4. Verify each flow end to end by listing its frames and reactions.
5. Data realism: use the BRK-220 bracket case (NCR-MNS-2026-014, 1,246 suspect parts, 529 above 195 kN, 14 returned, die T-42, defects from 20 Nov 21:55, inspector OP29); no invented people's names, use roles.

## 9. Report back (design-agent format)

```
Mode: <Screen|Flow|Prototype> · Persona: <who> · Device: <where>
Done when: <criteria, ticked>
Figma: <file link> · Prototype: <flow names + start frames>
[screenshots of key frames]
Research notes: <5–8 bullets: pattern → source → adopted/rejected>
Why it works: <3 bullets max>
Critique score: <x/5 per rubric area>
Decisions (with why): ...
Learnings: ...
Next: <one question>
```

If Figma is not connected or a call keeps failing, say so in one line and fall back to an HTML prototype (Signal tokens, clickable links between screens) published as an artifact, then offer to rebuild in Figma when it's available.