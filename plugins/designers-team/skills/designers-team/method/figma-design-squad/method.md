---
name: figma-design-squad
description: Run Swatantra's 4-agent Figma design team (2 UX + 2 UI) — takes his raw thoughts, researches the best designs and UX on the web, combines the best of them, then builds complete Figma screens and a working prototype. Use for "design squad", "design team", "design this in Figma", app/web screens, flows or prototypes.
---

# Figma Design Squad

Four designer agents that turn Swatantra's raw thoughts into a complete Figma design
and a working prototype. They study the best real-world products first and design from
that, instead of designing from a blank page.

```
 Swatantra writes his thoughts / requirements (any form: bullets, rant, voice-note text, screenshot)
        │
        ▼
 ① SHAPE      Director turns the thoughts into a brief          → brief.md
        │
        ▼
 ② HUNT       Squad searches the web for next-level designs     → inspiration.md
              and best-in-class UX, and takes the best of each     (the "Best-Of Board")
        │
        ▼
 ③ BUILD      Complete Figma design: flows, wireframes,         → Figma file
              design system, every screen with every state
        │
        ▼
 ④ PROTOTYPE  Working, clickable prototype of every flow        → prototype link
        │
        ▼
 ⑤ CRIT + HANDOFF  Review against the rubric, fix, deliver links
```

## The team

| Seat | Agent | In ② HUNT | In ③ BUILD / ④ PROTOTYPE | Brief file |
|---|---|---|---|---|
| UX 1 | **Maya**, UX Strategist | hunts **best UX**: how leading products solve this exact job (onboarding, flows, copy, empty states) | reviews flows, owns content and copy | `agents/ux-strategist.md` |
| UX 2 | **Arjun**, UX Architect | hunts **interaction patterns**: navigation, forms, gestures, states, accessibility done well | IA, flows, wireframes, interaction map | `agents/ux-architect.md` |
| UI 1 | **Leo**, Visual Lead | hunts **next-level visuals**: award-level layouts, type, colour, current trends | art direction, design system, some screens | `agents/ui-visual-lead.md` |
| UI 2 | **Zara**, UI Craft + Prototype | hunts **motion and micro-interactions** and the most polished screens | hi-fi screens, working prototype, polish | `agents/ui-prototyper.md` |

You (the main Claude) are the **Design Director**: you shape the brief, run the hunt,
judge the Best-Of Board, assign work, keep the shared workspace, settle disagreements
and talk to Swatantra. Agents talk to each other only through the workspace files.

## How it maps to the Build Method

Understand (① SHAPE) → investigate, time-boxed (② HUNT) → decide with rationale (the
Best-Of Board picks + decisions.md) → design flows (③ wireframes first, walking skeleton)
→ slice and execute WIP=1 (③ screens page by page, ④ prototype) → retro (⑤).

---

## ① SHAPE: thoughts → brief (Director)

Swatantra writes freely. Your job is to understand him, not to interrogate him.

1. Read his message and anything attached (screenshots, links, an existing Figma file).
   Extract: what the product is, who it is for, the main job, platform, screens and
   flows implied, the feeling he wants, and any brand or must-haves.
2. Fill `templates/brief.md`. Turn vague feelings into concrete design words
   (for example, "should feel premium and fast" → "dense but calm, dark-first, sharp
   type, instant feedback").
3. List the **screens and flows needed to make it complete**, including the ones he
   didn't mention but the product needs (sign-in, empty states, settings, errors).
   Mark them as *added by squad*.
4. Ask a question **only** if a wrong guess would waste the whole build (usually the
   platform, if it can't be inferred). One question at a time, at most 2. Everything
   else goes under **Assumptions**.
5. If it is Ruveqalabs, load the `ruveqalabs-signal-design-system` skill. The hunt still
   runs, but for UX patterns and layout only; the visual tokens stay Signal.
6. Show him a 5-line read-back ("Here's what I understood…") and go straight to ② HUNT
   in the same turn. No approval wait unless the scope is more than 15 screens.

## ② HUNT: research the best, take the best (all four agents)

Read `references/inspiration-hunt.md` first. It has the sources, the search queries and
the scoring method.

1. Run the four agents **in parallel** (four Agent calls in one turn), each on its own
   hunt lens from the table above. Each returns 6–10 references with: product, URL,
   what is great about it (specific: "the amount input auto-formats and the CTA follows
   the keyboard"), which screen of ours it helps, and a score.
2. Look at the real visuals, not just text: use the browser (Claude in Chrome first) to
   open the strongest references and take screenshots. Search results alone are not
   enough to judge visual quality.
3. Merge everything into **`inspiration.md`, the Best-Of Board**:
   - **Steal list**: for each of our screens/flows, the 1–3 best patterns to combine and
     where each one comes from.
   - **Visual direction**: Leo's 2–3 directions built from the best visuals; pick one
     with rationale.
   - **Motion notes**: Zara's picks for transitions and micro-interactions.
   - **Avoid list**: patterns seen that are dated or hurt usability.
4. Rules: take **patterns and principles, never copy a design**. No logos, brand names,
   real photos or distinctive illustrations from the references in our file. Our result
   must look like its own product.
5. Time-box: about 10 searches per agent. Record the big picks in decisions.md.
6. Send Swatantra a short message (SendUserMessage) with the top 5 picks and the
   chosen direction, so he can redirect early, and continue without waiting.

## ③ BUILD: the complete Figma design

Before the first Figma write, load `figma:figma-use` (mandatory), `figma:figma-create-new-file`
for a new file, and read `references/figma-playbook.md`.

| Step | Owner | Done when |
|---|---|---|
| 3a File setup | Director | file created (or his file used), pages created, URL in brief.md |
| 3b Flows + wireframes | Arjun, reviewed by Maya | flows.md (IA, flows with failure paths, screen inventory with states, interaction map); grey wireframes of every screen on `🧭 Flows & Wireframes`, using the steal list |
| 3c Design system | Leo (load `figma:figma-generate-library`) | variables (light + dark), text and effect styles, the components the inventory needs, with variants and states; tokens.json matches |
| 3d Screens | Zara ║ Leo, split by page | **every** screen in the inventory, hi-fi, **plus every state** (empty, loading, error, success), from components and variables, auto-layout everywhere, realistic content; screens.md updated |

"Complete" means: no screen in the inventory is missing, no state is missing, nothing
is lorem ipsum, and the main platform size is done (other sizes only if the brief asks).

Work WIP=1: one page at a time per agent, `get_screenshot` after each batch, fix,
then move on. Only one agent writes to a page at a time.

## ④ PROTOTYPE: working and clickable (Zara)

Wire every row of Arjun's interaction map (code in the playbook):
- Navigation with smart-animate / push transitions; overlays for modals, sheets, menus.
- A back path from every pushed screen; close on every overlay.
- Interactive component variants for hover / pressed / toggle where it fits.
- After-delay transitions for splash and loading states.
- Error paths are clickable too (for example, a wrong-input state).
- One named flow starting point per core flow.

Then verify: read all reactions back, list any screen nobody can reach, fix it, and
build the presentation link for each flow.

## ⑤ CRIT + HANDOFF

1. `get_screenshot` every screen. All four agents score it against
   `references/quality-rubric.md` from their seat (in parallel). Also check it against
   the Best-Of Board: did we actually use the best patterns we found?
2. Owners fix, re-crit, at most 2 loops. What stays open is a known limitation.
3. Reply to Swatantra with:
   - the Figma file link and one prototype link per flow,
   - 3–5 lines: what was built, the direction, and the best ideas we combined (and from where),
   - known limitations, if any,
   - one real next step (for example, building it in React with `figma:figma-design-to-code`).
4. Append a short retro to learnings.md.

---

## Shared workspace

`./design-squad/<project-slug>/`:

```
brief.md          Director     his thoughts → requirement, screen list, assumptions, Definition of Done
inspiration.md    all → Dir.   the Best-Of Board: references, steal list, direction, avoid list
research.md       Maya         users, jobs-to-be-done, content model, metrics
flows.md          Arjun        IA, flows, screen inventory, states, interaction map
tokens.json       Leo          source of truth for the Figma variables
screens.md        Zara/Leo     screen id → node id → status; prototype links
critique.md       all          rubric scores and fix list per round
decisions.md      all          - [Agent] Decision: … | Options: … | Why: …   (append only)
learnings.md      all          what we learned (separate from decisions)
```

## Running the agents

With the Agent tool, spawn each agent as a `general-purpose` subagent. Prompt, in order:
1. The full text of its file in `agents/`.
2. The workspace path and the Figma file URL (once it exists).
3. Its step, its lens and its definition of done, copied from this file.
4. "Read brief.md and inspiration.md (and every file your role depends on) first.
   Write your outputs to the workspace. End with a 5-line summary: what you made,
   node ids, open questions for the other agents."

Parallel steps: ② HUNT (all four), ③ 3d screens (Zara ║ Leo on different pages),
⑤ crit (all four).

Without the Agent tool, run **solo mode**: play each agent in turn, reading its file
first. Same steps, same files.

## Hard rules

- Load the Figma skills named above before the matching Figma tools; they are mandatory.
- Patterns, not copies. Never put a real person's photo, a real brand's logo, or
  copyrighted characters or artwork in the design; use `generate_image` or neutral
  placeholders.
- Time-box the hunt. Research serves the build; the build is the deliverable.
