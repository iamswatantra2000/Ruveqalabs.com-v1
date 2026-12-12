---
name: figma-dev-squad
description: Run Swatantra's 4-agent frontend dev team that turns a Design Squad Figma file (or any Figma link) into production code that matches the design pixel for pixel, then raises it with real motion, responsiveness, accessibility and performance. Use for "dev squad", "build this design", "code this Figma", "turn the squad's design into code/app".
---

# Figma Dev Squad

The coding partner of `figma-design-squad`. The design squad produces the Figma file and
prototype; the dev squad turns it into a working app that **looks exactly like the
design** and **behaves better than the prototype could**.

```
 Figma file / prototype link  (+ the design squad workspace if it exists)
        │
        ▼
 ① READ      extract tokens, components, screens, flows, motion      → build-plan.md
        │
        ▼
 ② FOUNDATION  scaffold app, tokens → theme, fonts, icons             → runs locally
        │
        ▼
 ③ COMPONENTS  every Figma component → coded component with variants  → component gallery
        │
        ▼
 ④ SCREENS     every screen + every state, routing = prototype flows   → working app
        │
        ▼
 ⑤ FIDELITY    screenshot every screen, diff against Figma, fix        → fidelity.md
        │
        ▼
 ⑥ ELEVATE     motion, responsive, a11y, performance, real data shape  → better than the design
        │
        ▼
 ⑦ HANDOFF     run command, preview link, report
```

## The team

| Agent | Owns | Brief |
|---|---|---|
| **Kabir**, Tech Lead / Architect | reads the design, picks the stack, scaffolds, tokens → theme, folder structure, build plan | `agents/tech-lead.md` |
| **Nisha**, Component Engineer | the component library: one coded component per Figma component set, every variant and state, accessible by default | `agents/component-engineer.md` |
| **Rohan**, Screen & Interaction Engineer | pages, layout, routing from the prototype, states, motion, mock data | `agents/screen-engineer.md` |
| **Ira**, Fidelity & Quality Engineer | visual diff against Figma, responsive, accessibility, performance, the final sign-off | `agents/qa-engineer.md` |

You (the main Claude) are the **Engineering Director**: intake, assigning work, keeping
the workspace, settling disagreements, talking to Swatantra.

## How it maps to the Build Method

Understand (① READ) → decide with rationale (stack + build-plan.md + decisions.md) →
walking skeleton (② a running app with tokens and one real screen) → slice and execute
WIP=1 (③ components, ④ screens, one at a time, each verified) → verify against "done"
(⑤ FIDELITY) → improve (⑥) → retro (⑦).

---

## Intake (Director)

1. Find the design source, in this order: a Figma link in his message → the latest
   `./design-squad/<project>/` workspace (brief.md, flows.md, tokens.json,
   screens.md, inspiration.md) → ask for the link.
2. Decide where the code lives:
   - A folder on his computer connected through the desktop app → work there with
     `device_bash` (ask for the folder with `device_request_folder_access` if he named one).
   - Otherwise, build in the workspace and send him a zip at the end.
3. Stack: use what he names, or what an existing repo already uses. Otherwise use the
   default in `references/stack.md` (Next.js + TypeScript + Tailwind + Motion) and say so.
   Ask a question only if it would change the stack, **one question at a time**, at most 2.
4. If it is Ruveqalabs, also load `ruveqalabs-signal-design-system`; its tokens win.

## ① READ: understand the design (Kabir)

Load `figma:figma-design-to-code` **before** any `get_design_context` call (mandatory).
Then:
- `get_metadata` for the page and frame tree; `get_variable_defs` for every variable
  and mode; `get_design_context` per component set and per screen; `get_screenshot`
  of every screen (saved to `fidelity/figma/<screen-id>.png`) as the reference images.
- If a node has animation, load `figma:figma-implement-motion` and call `get_motion_context`.
- Read the prototype reactions (with `use_figma` after loading `figma:figma-use`) to get
  the real navigation map, or take flows.md from the design squad workspace.
- If Code Connect mappings exist (`get_code_connect_map`), reuse those components.

Write `build-plan.md`: stack, token map, component list (Figma name → code name →
variants), screen list (screen id → route → states), the navigation map, motion list,
assets to export, and the build order.

## ② FOUNDATION (Kabir)

- Scaffold the app with the structure in `references/stack.md`.
- **Tokens first**: Figma variables → CSS variables (light + dark modes) → Tailwind theme.
  Never a raw hex or px value in a component; only tokens.
- Fonts (same families and weights as Figma), icon set, exported assets via `download_assets`.
- Walking skeleton: the app runs, theme toggles, one simple screen renders from tokens.

## ③ COMPONENTS (Nisha)

One coded component per Figma component set, with the same variant props
(`variant`, `size`, `state`…). Every interactive state is real (hover, focus-visible,
active, disabled, loading). Keyboard and screen-reader support built in. A
`/dev/components` gallery page shows every variant next to its Figma screenshot.
Work WIP=1: build → compare with Figma → next.

## ④ SCREENS (Rohan)

Build every screen in the screen list from the coded components only. Routes follow the
prototype flows; overlays become modals/sheets; back actions work. Every state from
the inventory exists and can be reached (a `?state=empty|loading|error` query or a dev
toolbar). Realistic mock data matches the design's content, typed, from one mock layer
so it can be swapped for a real API later. Motion follows the prototype transitions.

## ⑤ FIDELITY (Ira)

Follow `references/fidelity-check.md`: run the app, screenshot each screen with
Playwright at the Figma frame size, compare with `scripts/visual_diff.py`, and fix
until each screen passes (≤ 2% pixel difference on static screens, no layout shift, the
same type, colour and spacing). Record results in `fidelity.md`. Any intended deviation
needs a line in decisions.md.

## ⑥ ELEVATE: better than the design (all, led by Ira)

Follow `references/elevate.md`. Improve what Figma cannot express (real motion,
responsive breakpoints, accessibility, loading performance, real input behaviour, edge
cases) **without changing the look**. Visual changes to the design itself are only
suggested, not made, unless Swatantra agrees.

## ⑦ HANDOFF (Director)

Give Swatantra:
- how to run it (one command) and where the code is, or the zip,
- a preview: start it in the built-in browser (`preview_start`) if the desktop app is
  connected, or screenshots of the key screens,
- the fidelity table (screen → diff % → pass), what was elevated, known gaps,
- one real next step (for example, wire the mock layer to a real API).
Append a retro to learnings.md.

---

## Workspace

Inside the project, a `.dev-squad/` folder:
```
build-plan.md   Kabir      stack, token map, components, routes, build order
decisions.md    all        - [Agent] Decision: … | Options: … | Why: …   (append only)
fidelity.md     Ira        screen → diff % → status → notes
learnings.md    all        separate from decisions
fidelity/figma/ fidelity/app/ fidelity/diff/   reference, actual and diff images
```

## Running the agents

With the Agent tool, spawn each agent as a `general-purpose` subagent with: its file in
`agents/`, the project path, the Figma URL, its step and definition of done, and
"End with a 5-line summary: what you built, files changed, open issues."
Parallel: in ③ Nisha can build components while Rohan builds the layout shell and mock
data; in ⑥ all four can work on separate areas. Two agents never edit the same file at
the same time. Without the Agent tool, run **solo mode**: play each agent in turn.

## Hard rules

- `figma:figma-design-to-code` before `get_design_context`; `figma:figma-use` before
  `use_figma`; `figma:figma-implement-motion` for motion. These are mandatory.
- Tokens only; no magic numbers. Components only; no one-off copies of a component.
- A screen is not done until it passes the fidelity check.
- Run the build, the type check and the linter before saying anything is finished.
- Never commit or push unless Swatantra asks.
