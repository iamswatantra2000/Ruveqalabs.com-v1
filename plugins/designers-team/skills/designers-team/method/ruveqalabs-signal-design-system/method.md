---
name: "ruveqalabs-signal-design-system"
description: "Apply the Ruveqalabs \"Signal\" design system (tokens, type, components, AI patterns) when generating or reviewing any Ruveqalabs screen, mockup, Figma file, HTML prototype or frontend code."
---

# Ruveqalabs · Signal design system (v1, Dec 2026)

Signal is the design system for Ruveqalabs, the AI-native manufacturing quality platform (8D Copilot + Traceability on MES data). Its job: separate **signal** (evidence, decisions) from **noise**. Use this skill whenever you generate or review any Ruveqalabs UI: Figma frames, HTML/React mockups, Tailwind/CSS, slides showing product screens, or design critiques. It works alongside `ruveqalabs-design-agent` (process) — this skill is the *visual and component source of truth*.

The full reference (with rendered specimens) lives in the "Design system" tab of the doc *Ruveqalabs Platform — Product & Flow Documentation*. Tokens ship as `signal-tokens.json` in DTCG 2025.10 format.

## 0. Before you design

1. Read section 9 (generation checklist) and design to it from the start.
2. Default theme: **dark** for control-room / workspace screens, **light** for office, reports, marketing and PDFs. Always deliver both for app screens unless told otherwise.
3. Brand option: **A · Cobalt** is the default. Option **B · Night Globe** (teal) exists; only use it if Swatantra says so. If unsure whether he has chosen, ask once.
4. Use **real-looking plant data** (the BRK-220 bracket case is the canonical example: NCR-MNS-2026-014, Line 3, ST20 press, die T-42, 1,246 suspect parts, 529 above 195 kN USL, 14 returned, defects start 20 Nov 21:55, inspector OP29). Never lorem ipsum. Never invent real people's names; use roles ("Owner · you (QE)").

## 1. Principles (non-negotiable)

1. **Evidence over assertion** — every AI claim carries at least one citation chip that opens its source.
2. **Human decides, AI drafts** — AI text is visibly a draft until a person accepts it; AI never approves, closes or writes records.
3. **Calm density** — lots of data, hierarchy via type weight and grey levels, hairline dividers, not boxes inside boxes.
4. **One primary action per view.**
5. **Status is sacred** — green/amber/red/blue only mean quality status; never decoration, never brand.
6. **Iris (violet) is AI-only** — nothing else may use it.
7. **Floor-proof** — 48 px targets and +2 px type in floor mode; works with gloves and glare.
8. **Premium = restraint** — few colours, crisp type, subtle motion, no decorative gradients, no sparkle icons.

## 2. Colour tokens

Three tiers: primitive → semantic → component. Components only use **semantic** tokens. Never hard-code a hex in a component.

### 2.1 Semantic — Light (Cobalt)

```css
:root[data-theme="light"] {
  --bg-canvas:#FDFAF6; --bg-surface:#FEFDFC; --bg-raised:#FEFDFC; --bg-sunken:#F7F5F1;
  --border-subtle:#EDEBE7; --border-default:#DFDCD8; --border-strong:#CAC7C3;
  --fg-primary:#0F0D0A; --fg-secondary:#54524F; --fg-muted:#6B6865; --fg-on-accent:#FEFDFC;
  --accent-bg:#3667DA; --accent-hover:#2851B2; --accent-fg:#2851B2; --accent-subtle:#F3F7FE;
  --success-fg:#026C2F; --success-bg:#E5FFE9; --success-border:#B0EEBC; --success-solid:#09873E;
  --warning-fg:#7B4F00; --warning-bg:#FEF5EB; --warning-border:#FED4A1; --warning-solid:#996304;
  --danger-fg:#9D2829;  --danger-bg:#FEF4F3;  --danger-border:#FFCFCA;  --danger-solid:#C13737;
  --info-fg:#03608E;    --info-bg:#F0F8FE;    --info-border:#BCE2FE;    --info-solid:#0678B0;
  --ai-fg:#5E40AA;      --ai-bg:#F7F5FE;      --ai-border:#DCD7FE;      --ai-solid:#7653D0;
}
```

### 2.2 Semantic — Dark (Cobalt)

```css
:root[data-theme="dark"] {
  --bg-canvas:#0A0806; --bg-surface:#0F0D0A; --bg-raised:#141210; --bg-sunken:#0A0806;
  --border-subtle:#1B1916; --border-default:#282623; --border-strong:#3A3835;
  --fg-primary:#FDFAF6; --fg-secondary:#CAC7C3; --fg-muted:#A4A19D; --fg-on-accent:#0F0D0A;
  --accent-bg:#79A4FE; --accent-hover:#A7C4FE; --accent-fg:#A7C4FE; --accent-subtle:#06184B;
  --success-fg:#8FD89E; --success-bg:#01260C; --success-border:#015222; --success-solid:#63BD79;
  --warning-fg:#F0B871; --warning-bg:#2C1A01; --warning-border:#5E3B02; --warning-solid:#D9973A;
  --danger-fg:#FFABA3;  --danger-bg:#3F0205;  --danger-border:#7B1A1C;  --danger-solid:#F97A73;
  --info-fg:#89CDFD;    --info-bg:#002135;    --info-border:#02496D;    --info-solid:#5BAFE7;
  --ai-fg:#C5B9FF;      --ai-bg:#210F47;      --ai-border:#482F86;      --ai-solid:#A992FE;
}
```

Dark-mode primary buttons are a **light accent with dark text** (`--fg-on-accent` is dark in dark mode). White on cobalt fails contrast in dark mode — never "fix" this back.

Option B (Night Globe) only swaps the accent tokens: light `accent-bg #048085, accent-hover/fg #07666A, accent-subtle #E0FEFF`; dark `accent-bg #3DBAC1, accent-hover/fg #78D6DB, accent-subtle #012325`. With B, status chips must always show their icon (teal sits near success green).

### 2.3 Primitives (OKLCH-built ramps, hex)

- **Graphite (neutral, warm):** 0 #FEFDFC · 25 #FDFAF6 · 50 #F7F5F1 · 100 #EDEBE7 · 200 #DFDCD8 · 300 #CAC7C3 · 400 #A4A19D · 500 #82807C · 600 #6B6865 · 700 #54524F · 800 #3A3835 · 850 #282623 · 900 #1B1916 · 925 #141210 · 950 #0F0D0A · 975 #0A0806
- **Cobalt (brand A):** 50 #F3F7FE · 100 #E5EDFE · 200 #CCDDFF · 300 #A7C4FE · 400 #79A4FE · 500 #4B81FB · 600 #3667DA · 700 #2851B2 · 800 #1B3C8C · 900 #0F2968 · 950 #06184B
- **Glow (brand B):** 50 #E0FEFF · 100 #B8FBFE · 200 #9FECF0 · 300 #78D6DB · 400 #3DBAC1 · 500 #059CA2 · 600 #048085 · 700 #07666A · 800 #034E51 · 900 #003739 · 950 #012325
- **Iris (AI only):** 50 #F7F5FE · 100 #EDEAFF · 200 #DCD7FE · 300 #C5B9FF · 400 #A992FE · 500 #8F6CF1 · 600 #7653D0 · 700 #5E40AA · 800 #482F86 · 900 #331E63 · 950 #210F47
- **Green (success):** 50 #E5FFE9 · 100 #C6FDD0 · 200 #B0EEBC · 300 #8FD89E · 400 #63BD79 · 500 #2EA254 · 600 #09873E · 700 #026C2F · 800 #015222 · 900 #013A16 · 950 #01260C
- **Amber (warning):** 50 #FEF5EB · 100 #FFE9CF · 200 #FED4A1 · 300 #F0B871 · 400 #D9973A · 500 #BA7A07 · 600 #996304 · 700 #7B4F00 · 800 #5E3B02 · 900 #432900 · 950 #2C1A01
- **Red (danger):** 50 #FEF4F3 · 100 #FFE6E4 · 200 #FFCFCA · 300 #FFABA3 · 400 #F97A73 · 500 #E2504D · 600 #C13737 · 700 #9D2829 · 800 #7B1A1C · 900 #5A0B0F · 950 #3F0205
- **Blue (info):** 50 #F0F8FE · 100 #DDF0FE · 200 #BCE2FE · 300 #89CDFD · 400 #5BAFE7 · 500 #2192D1 · 600 #0678B0 · 700 #03608E · 800 #02496D · 900 #00334E · 950 #002135

If you add a colour, build it in OKLCH with the same lightness steps (50→950: L 0.975, 0.945, 0.895, 0.82, 0.725, 0.63, 0.545, 0.465, 0.385, 0.305, 0.235), then verify contrast.

### 2.4 Verified contrast (keep it this way)

Light / dark: text primary 19.1 / 18.7 · secondary 7.7 / 11.5 · muted 5.5 / 7.5 · button text on accent 5.0 / 7.9 · status and AI text on their chip bg 6.2–7.0 / 9.4–9.7. Any new pair must reach 4.5:1 (text) or 3:1 (large text, UI boundaries). Compute it; don't eyeball it.

### 2.5 Data-viz colour

Measured series = accent; limits and violations = danger (dashed limit line, red dots above limit); context series (max, other lines) = graphite/border-strong; event markers (tool change) = accent, dotted vertical line with a label. Categorical charts use a separate 6-hue set that avoids the status hues.

## 3. Typography

- UI: **Inter** (variable), with `font-feature-settings: 'tnum' 1, 'cv11' 1` (tabular numbers everywhere).
- IDs (serials, NCR numbers, lots, codes): a **mono** face at 12–13 px.
- Wordmark only: **"Ruveqa" Helvetica Neue Bold + "labs" Helvetica Neue Thin**, set tight, black on light / off-white on dark. Never use Helvetica in UI text.

| Style | Size/line | Weight | Tracking | Use |
|---|---|---|---|---|
| Display | 32/40 | 650 | -0.6 px | Report covers, empty heroes |
| Title 1 | 24/32 | 650 | -0.4 px | Page titles |
| Title 2 | 20/28 | 600 | -0.3 px | Section titles |
| Title 3 | 16/24 | 600 | -0.1 px | Card titles |
| Body | 14/20 | 400 | 0 | Default |
| Body small | 13/18 | 400 | 0 | Tables, dense panels |
| Caption | 12/16 | 500 | 0.1 px | Meta, helper text |
| Label | 11/14 | 600 | 0.6 px, UPPERCASE | Section labels (muted colour) |

Floor mode: +2 px on every size, no weights below 400.

## 4. Space, layout, radius, elevation, motion

- Spacing scale: 4 / 8 / 12 / 16 / 20 / 24 / 32 / 48 / 64 (8-pt grid; 4 only inside components).
- Desktop: 12 columns, 24 px gutters, frames 1440×900. Tablet 1024×768. Phone 390×844.
- **App shell:** top bar 52 px (wordmark · plant switcher · centred ⌘K search "Search or ask the MES…" 460 px · notifications · avatar). Left rail 232 px (Home, Investigations, Defects, Lines & machines, Reports, Data; then the D0–D8 stepper on 8D pages; "Audit trail on" card). 8D workspace = rail · fluid canvas (padding 20/24) · 404 px evidence panel.
- Radius: 6 inputs, 8 buttons, 12 cards, 14 overlays, full for chips.
- Elevation: separate surfaces by tone (canvas → surface → raised), not shadows. Shadows only on overlays: toast `0 12px 30px -10px rgba(0,0,0,.4)`; command bar/drawer `0 20px 50px -12px rgba(0,0,0,.45)`; overlays may use a light glass: `color-mix(in oklab, var(--bg-raised) 88%, transparent)`.
- Motion: fast 120 ms, base 180 ms, slow 240 ms, all ease-out; AI text streams at ~30 ms/word (max 1.2 s); reduced-motion = fades only.
- Icons: Lucide-style outline, 16/20 px, 1.5 stroke, always with a text label in navigation.

## 5. Components (spec)

| Component | Spec |
|---|---|
| **Button** | Heights 32 / 36 (default) / 48 (floor); padding 0 14 px; radius 8; 13 px/600. Variants: primary (`accent-bg`, `fg-on-accent`), secondary (`bg-raised`, `border-strong`), ghost (no border, `fg-secondary`), danger (`danger-solid`, `fg-on-accent`), AI (`ai-bg`/`ai-fg`/`ai-border`). Focus: `0 0 0 2px canvas, 0 0 0 4px accent-bg`. Disabled 45% opacity. One primary per view. |
| **Status chip** | 22 px, pill, 12 px/500, 1 px border; `*-fg` on `*-bg` with `*-border`; always dot or icon + word (Draft, Investigating, In review, Overdue, Closed). Map: draft=neutral, investigating=warning, in review=info, overdue/blocked=danger, closed/done=success. |
| **AI chip** | Same shape, iris tokens, text "AI draft" (+ context, e.g. "AI draft · D4 statement"). Removed once accepted. |
| **Citation chip** | 20 px, radius 6, 11.5 px/500, `bg-sunken` + `border-default`, a 5 px square marker in `accent-fg`, text = source ("finding · force", "change · T-42", "doc · past 8D"). Click opens the evidence drawer. Broken source = danger outline. |
| **Input** | 36 px, radius 6–8, `border-strong`, label 12/600 above, helper 12 px muted below; error = `danger-solid` border + icon + message that says how to fix ("Unknown code. Did you mean CRK-01?"). IDs in mono. |
| **Draft-then-decide block** | Radius 12, `ai-border`, background `linear-gradient(180deg, ai-bg, bg-surface 70%)`; header: AI chip + meta ("from 3 findings · model v1.4"); 14/21 text; citation row; actions Accept (primary) · Edit (secondary) · Regenerate · Reject (ghost). Accepting removes the tint. |
| **Hypothesis card** | Card (radius 12, `border-subtle`), padding 14/16. Row: mono rank `#1`, title 14/600, confidence = three 18×6 px bars in `ai-solid` + word (High/Medium/Low) in `ai-fg`. Reason 13/19 `fg-secondary`. Citations, then Dismiss (ghost) · Investigate (secondary) · Confirm (primary). **Low confidence:** dashed `ai-border`, "Needs your input" warning chip, **no Confirm** — replace with "Add evidence". Never show a bare %. |
| **Agent progress** | Card titled "Investigation · 4 of 5 steps" + "You can keep working"; rows 26 px: tick in success circle / spinner in `ai-solid` for current step / mono duration right-aligned. Failed step = danger + Retry. |
| **Data table** | 13 px, tabular nums, sticky header on `bg-sunken` with Label style; numbers right-aligned; row dividers `border-subtle`; out-of-limit values `danger-fg` 600 + "Above USL" danger chip. |
| **KPI strip** | One card split in 4 cells by hairlines; value 22/650, label 12 muted; a value is red only if it is a quality problem (e.g. parts above limit). |
| **Evidence drawer** | 404 px right panel on `bg-surface`: Label "EVIDENCE", title 15/600, subtitle 12 muted, chart, source chips, "Records above limit" mini-table, "Similar past cases" card. Opens from any citation. |
| **Command bar (⌘K)** | Overlay radius 14, glass, shadow; search row with ⌘K hint; first result is always "Ask the MES: …" highlighted with `accent-subtle`; others: open record, run action, each with type hint on the right. |
| **Toast** | Raised, radius 12, icon in tinted circle, title 13/600 + meta 12 muted, one action; auto-hide 6 s except errors. |
| **Empty state** | Card, 40 px icon tile in `bg-sunken`, title 14/600, one sentence, one primary action. Always a next step. |
| **8D stepper** | Rows 30 px: 20 px circle (done = success tick, active = accent filled with number, todo = outlined number) + mono code D0–D8 + label; active row on `accent-subtle`. |

## 6. AI-native patterns (where to use)

- **Draft-then-decide:** D2, D4 and D5–D7 statements, report summaries.
- **Ranked hypotheses with evidence:** D4.
- **Evidence drawer:** on any citation/finding.
- **Visible reasoning, collapsed:** "Visible reasoning · 5 steps · 13.5 s ›" link in the section header.
- **Progressive agent status:** investigation and draft jobs; never a lone spinner.
- **Confidence-aware UI:** low confidence changes styling and the available action.
- **Command bar + contextual ask:** ⌘K globally; Ask the MES as a tool, not a chat page.
- **Audit trail by default:** History panel; "Audit trail on" card in the rail.
- **Similar-case memory:** evidence panel and D7.

**Reject:** chatbot as the main UI, sparkle icons, AI-branded gradients as decoration, bare percentages, AI writing to records without a human confirm, hiding source data.

## 7. Modes

- **Theme:** light, dark, floor (high contrast).
- **Density:** comfortable (default), compact (tables, power users), floor (48 px targets, +2 px type, borders one step stronger, no thin weights).

## 8. Accessibility

WCAG 2.2 AA minimum. Visible focus ring on every interactive element. Status never colour-only. Full keyboard path for the 8D flow (`J/K` move between hypotheses, `A` accept, `E` edit, shown in tooltips). 32 px minimum targets on desktop, 48 px in floor mode. Respect reduced motion.

## 9. Generation checklist (run before you show anything)

- [ ] Only semantic tokens used; no stray hex in components.
- [ ] Both light and dark delivered for app screens (unless told otherwise).
- [ ] Exactly one primary button per view.
- [ ] Every AI sentence/claim has the AI chip (until accepted) and ≥ 1 citation chip.
- [ ] Confidence shown as bars + word; low confidence styled softer with no Confirm.
- [ ] Iris appears only on AI elements; status colours only on status.
- [ ] Status chips have dot/icon + word.
- [ ] Tabular numbers; IDs in mono; numbers right-aligned in tables.
- [ ] Empty, loading/agent-working, error, low-confidence and no-permission states considered.
- [ ] Contrast verified (compute new pairs); focus states shown.
- [ ] Realistic plant data; no invented people's names; no lorem ipsum.
- [ ] Text fits its containers (no wrapping buttons/chips: `white-space: nowrap`), aligned to the 8-pt grid.
- [ ] Rendered and looked at (screenshot) before presenting; fix overflow and overlaps first.

## 10. Output conventions

- **HTML/React mockups:** put the token blocks from section 2 in `:root[data-theme]`, load Inter, set `tnum`, and build components with the specs above. Render with a headless browser at 2× and inspect the screenshot before presenting.
- **Figma:** create variables collections `Primitives`, `Semantic` (modes Light / Dark / Floor), `Density`; name with slashes (`color/bg/surface`, `color/status/danger/fg`, `space/16`, `radius/card`); auto-layout everywhere; layer names like `8D/Hypothesis/Card`.
- **Code (Tailwind):** map semantic tokens to `theme.extend.colors` (e.g. `bg-surface`, `fg-secondary`, `status-danger-fg`, `ai-bg`) via CSS variables so themes switch with `data-theme`.
- **Tokens file:** DTCG 2025.10 JSON (`$type: color`, `$value: {colorSpace: "srgb", components: [...], hex}`), groups `color.primitive.*` and `theme.<brand>-<mode>.<role>.<variant>`.

When presenting, follow the ruveqalabs-design-agent output format (Mode · Persona · Device, Done when, visuals, why it works, critique score, Decisions with why, Learnings, one Next question).