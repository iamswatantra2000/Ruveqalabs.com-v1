Signal is the design system for **Ruveqalabs**, the AI-native manufacturing quality platform. Its first product is the 8D/CAPA Copilot: NCR → containment → root cause from MES data → 8D draft → approval → CAPA → verification. Signal's one job is to separate **signal** (evidence, decisions) from **noise**.

Build every Ruveqalabs screen from these tokens and components only. Never hard-code a hex value, a font size or a spacing value in a component.

## Principles

1. **Evidence over assertion.** Every AI claim carries at least one citation chip that opens its MES source (serial, station, record). No citation, no claim.
2. **Human decides, AI drafts.** AI text stays visibly a draft (`ai-*` tokens + "AI draft" chip) until a person accepts it. AI never approves, closes or writes records. Every accept, edit, reject and regenerate is undoable and logged.
3. **Calm density.** Quality engineers want data. Build hierarchy with type weight and `fg-*` levels and hairline `border-subtle` dividers, not boxes inside boxes.
4. **One primary action per view.** Exactly one `accent-bg` button per screen.
5. **Status is sacred.** `success-*`, `warning-*`, `danger-*`, `info-*` mean quality status only. Never decoration, never brand. Always colour + icon + word.
6. **Iris is AI only in the product.** `ai-fg`, `ai-bg`, `ai-border`, `ai-solid` appear on AI drafts, suggestions, confidence and AI badges, and nowhere else. The one exception is the marketing brand gradient (cobalt → iris, `brand-*` tokens), see rule 8.
7. **Floor-proof.** On the line-side tablet use the `floor` theme: 48 px targets (`control-floor`), +2 px type (`floor-*` styles), borders that carry 3:1.
8. **Premium is restraint.** Few colours, crisp type, subtle motion, no sparkle icons. No decorative gradients in the product. On marketing surfaces only (website, decks, launch art) the cobalt → iris brand gradient is allowed through `brand-from`/`brand-to` (small brand tiles and pills, glows, rendered art) and `brand-text-from`/`brand-text-to` (one accent line of a display headline). Never on status, data, AI drafts, body text or the primary button.

## Content

- Use the real case for every sample: complaint **CC-2026-118**, **NCR-MNS-2026-014**, part **BRK-220**, Line 3, press **ST20**, die **T-42**, **1,246** suspect parts, **529** above the **195 kN** USL, operator certification expired. Never lorem ipsum, never invented people: use roles ("Owner · Quality Engineer", "Approver · Quality Manager").
- Sentence case everywhere. Buttons are verb-first: "Contain parts", "Accept draft", "Request approval".
- Numbers carry their unit after a space: `198.4 kN`, `1,246 parts`, `21:55`. Dates `20 Nov 2026`, times 24-hour.
- Identifiers (NCR, complaint, serial, lot, die, station) are set in the `id` style (mono).
- Errors say what happened and how to fix it: "Unknown defect code CRK-1. Did you mean CRK-01?"
- AI copy is hedged by confidence, never by filler: High states, Medium suggests, Low asks ("Needs your input: was die T-42 re-shimmed?").
- No emoji. No exclamation marks.

## Colour

Three tiers: **primitives** (`graphite-*`, `cobalt-*`, `iris-*`, `green-*`, `amber-*`, `red-*`, `blue-*`, OKLCH-built ramps exported to hex) → **semantic** tokens → components. Components use semantic tokens only; primitives exist so semantic tokens can alias them.

Themes, set with `data-theme` on `<html>`:

| Theme | When | Bar |
|---|---|---|
| `dark` (default) | Quality engineer's desk, control rooms, the 8D workspace | WCAG 2.2 AA |
| `light` | Offices, approvals on a laptop, reports, PDF exports | WCAG 2.2 AA |
| `floor` | Line-side tablet: gloves, glare, distance | Text ≥ 7:1 (AAA), every boundary ≥ 3:1 |

`floor` is light-polarity on purpose: dark text on a near-white ground stays readable under shop-floor lighting and screen glare, where a dark UI turns into a mirror.

Roles:

- Grounds: `bg-canvas` (page) → `bg-surface` (cards, panels) → `bg-raised` (overlays); `bg-sunken` for table headers, citation chips and query blocks.
- Text: `fg-primary` (body, values), `fg-secondary` (supporting), `fg-muted` (meta, labels). All three pass on every ground in every theme.
- Lines: `border-subtle` (dividers), `border-default` (chips), `border-strong` (secondary buttons), `border-control` (every input, select, checkbox, radio and switch: 3:1 in every theme).
- Brand: `accent-bg` + `fg-on-accent` for the primary button; `accent-fg` for links and active tabs; `accent-subtle` for selected rows and the active nav item. In `dark` the primary button is light cobalt `#79A4FE` with dark text `#0F0D0A` (7.9:1). Never put white text on it.
- Status: `{success|warning|danger|info}-fg` text on `-bg` chip with `-border`; `-solid` for dots, icons and chart marks.
- AI: `ai-fg` on `ai-bg` with `ai-border`; `ai-solid` for confidence bars and the AI-working indicator.
- Brand gradient (marketing only): `linear-gradient(135deg, brand-from, brand-to)` with `fg-on-brand` icons for brand tiles and pills; `linear-gradient(90deg, brand-text-from, brand-text-to)` clipped to text for one display-headline accent line. All pairs pass 4.5:1 in every theme (dark: on-brand 4.9 / 5.2, headline 11.4 / 7.8 on bg-canvas).
- Focus: `shadow-focus` (2 px `bg-canvas` gap + 2 px `focus-ring`) on every interactive element.

Contrast for every pair is computed live in **Contrast matrix** (Foundations). All 39 pairs pass in all three themes.

Data viz: measured series `accent-bg`; USL/LSL limits and violations `danger-solid` (dashed limit line, filled dots above it); context series `border-strong`; event markers (die change T-42) `accent-fg`, dotted vertical line with a label.

## Type

Four faces, each with one job (see the **Typefaces** card). All are SIL OFL 1.1 and ship as woff2 in `fonts/`.

- **Inter** (`--font-sans`): all UI text, body, labels, captions and tables, with `font-feature-settings: 'tnum' 1, 'cv11' 1` on the root so every figure is tabular.
- **Funnel Display** (`--font-display`): `display` and `title-1` to `title-3` (and their `floor-*` versions), `floor-data-kpi`, and the wordmark. Never body text, labels, buttons or tables.
- **Bitcount Grid Double** (`--font-signal`): the numbers that are the signal: `data-kpi` (22/28) on KPI tiles and `signal-numeral` (48/48) for live counters on line displays and report covers ("1,246 suspect parts", "529 above USL"). Figures and short units only, 22 px and up. Never in sentences, tables, buttons, IDs, or the `floor` theme, where its dotted strokes break up in glare.
- **IBM Plex Mono** (`--font-mono`): identifiers in the `id` style (NCR, complaint, serial, lot, die, station) and generated MES queries in `code`.
- Scale (desktop & tablet): `display` 32/40 · `title-1` 24/32 · `title-2` 20/28 · `title-3` 16/24 · `body` 14/20 · `body-sm` 13/18 · `caption` 12/16 · `label` 11/14 uppercase in `fg-muted` · `data` 13/18 for tables · `data-kpi` 22/28 · `signal-numeral` 48/48.
- Floor: use the `floor-*` styles: +2 px on every size, no weight under 400, body at 500 for glare, KPI values in Funnel Display.
- Numbers in tables are right-aligned. A value is `danger-fg` 600 only when it is a quality problem (e.g. 198.4 kN above the 195 kN USL).
- Brand: Funnel Display also sets the logo: "Ruveqa" Bold + "labs" Light (`wordmark-ruveqa`, `wordmark-labs`, class `sg-wordmark`). Use the outlined files in the **Logos** group wherever an image can go.

## Space, size, radius

- Spacing is an 8-pt grid with a 4 px half-step inside components: `space-1` 4 · `space-2` 8 · `space-3` 12 · `space-4` 16 · `space-5` 20 · `space-6` 24 · `space-8` 32 · `space-12` 48 · `space-16` 64. Token numbers equal Tailwind's (`space-4` = `p-4`).
- Layout: desktop 1440×900 on 12 columns with 24 px gutters; line-side tablet 1024×768; phone 390×844. App shell: `topbar-h` 52, `rail-w` 232, `evidence-w` 404.
- Targets: `control-md` 36 default, `control-sm` 32 minimum on desktop, `control-lg` 44 minimum on any tablet, `control-floor` 48 in `floor`.
- Radius: `radius-input` 6 · `radius-button` 8 · `radius-card` 12 · `radius-overlay` 14 · `radius-full` for pills and avatars.
- Borders: `border-hairline` 1 px everywhere; `border-thick` 2 px for Floor controls and selected cards.

## Elevation and motion

- Separate surfaces by tone, not shadow. Shadows only on overlays: `shadow-toast` (toasts, popovers, tooltips), `shadow-overlay` (dialogs, drawers, command bar).
- Durations: `duration-fast` 120 ms (hover, toggles), `duration-base` 180 ms (popovers, toasts), `duration-slow` 240 ms (drawers, dialogs). Curves: `ease-out` entering, `ease-in` leaving. AI text streams at `duration-stream` (30 ms/word, ≤ 1.2 s per block).
- `prefers-reduced-motion`: opacity fades only, no movement, streamed text appears whole.
- Disabled is `opacity-disabled` (0.45) plus `aria-disabled` and a not-allowed cursor; never the only cue.

## Logo

The Ruveqalabs logo (v1.0, 4 Dec 2026) tells the product story in one line: two pale **noise traces** fade in from the left and settle into one **evidence line**, which underlines the name and ends in a lit **root-cause sphere**. The wordmark is Funnel Display, "Ruveqa" Bold + "labs" Light, converted to outlines. The **Logo** card shows every version; the files are in the **Logos** asset group.

- Layouts: **horizontal** (primary), **stacked** (square spaces, social), **mark** (icon alone: app, avatar, favicon, collapsed rail), **wordmark** (name alone: inline and legal lines).
- Colourways: **light** on `bg-canvas`/`bg-surface` light (default) · **dark** on dark grounds (the 8D workspace) · **cobalt** on `accent-bg` light (marketing) · flat **black** / **white** with no depth, where noise traces become dots (fax, stamps, laser marking, emboss).
- The mark and logo are free-standing: never inside a tile, badge or box.
- Clear space: 2 × the sphere's diameter on every side. Minimum size: horizontal 120 px (30 mm in print), stacked 72 px, mark 20 px. At 20 px and below use `favicon.svg`, the simplified flat cut.
- Its 3D shading (tubes, sphere and soft ground shadow, all cobalt) is the one allowed exception to "no decorative gradients". Never recolour it (never iris, never status colours), stretch it, rotate it (signal always flows left to right), or add glows, outlines or sparkles.
- Top bar: horizontal at 132 px wide; it is the home link, with hover `bg-sunken`, focus `shadow-focus`, pressed `border-subtle`. Collapsed rail: the mark at 28 px.
- **Intro animation** (website first visit, app launch): the mark appears, stretches into the full logo as the sphere rolls right and pulls the evidence line out, and the name is revealed behind it. About 3 s, then it holds or fades into the page. Show it once per visit, cut it as soon as the page is ready, and show the static logo under `prefers-reduced-motion`. It is the one logo motion; AI work keeps the iris `loader-circle`.

## Iconography

Use only the **Icons** asset group: 87 Lucide v0.460.0 outline icons (ISC), stroke 1.5, `currentColor`, picked by role (navigation, status, actions, quality & MES, AI & evidence). The **Icons** card shows them all; `assets/Icons/README.md` says what each one means.

- In code use `lucide-react@0.460.0` with `strokeWidth={1.5}` and the same names (`triangle-alert` → `TriangleAlert`). If an icon isn't in the set, add it to the set first rather than using it ad hoc.
- Sizes: `icon-sm` 16 px in dense UI and tables, `icon-md` 20 px in navigation and the `floor` theme.
- Navigation icons always have a text label. Icon-only buttons get an `aria-label` and a tooltip; decorative icons are `aria-hidden`.
- Status icons are fixed: `circle-check` success, `triangle-alert` warning, `octagon-x` danger, `info` info. NCR states: `circle-dashed` draft, `scan-search` investigating, `shield-check` contained, `eye` in review, `list-todo` actions open, `circle-dot-dashed` verifying, `circle-check` closed. Colour them `{status}-fg` and always place the word beside them.
- No sparkle or magic icon for AI. AI is marked by the iris chip and the word "AI"; `loader-circle` in `ai-solid` shows AI working, `cloud-off` shows AI unavailable.

## Accessibility

WCAG 2.2 AA minimum everywhere; `floor` meets AAA for text. Visible `shadow-focus` on every interactive element. Status never colour-only. Full keyboard path through the 8D flow (`J`/`K` between hypotheses, `A` accept, `E` edit, shown in tooltips). Respect reduced motion.

## Code

- `project/tokens.css`: runtime CSS variables; switch themes with `<html data-theme="dark|light|floor">`.
- `project/exports/tailwind.css`: Tailwind v4 `@theme` mapping (verified with Tailwind 4.1). The default palette is removed so components cannot use stray colours. Background tokens drop `bg-` (`bg-surface`, `bg-canvas`), border tokens drop `border-` (`border-subtle`, `border-control`); all others keep their names (`text-fg-primary`, `bg-accent-bg`, `text-danger-fg`, `bg-ai-bg`). Adds `floor:` and `dark:` variants and `shadow-*`, `duration-*`, `h-control-*`, `focus-ring`, `tnum` utilities.
- Fonts in Next.js: `next/font/google` with `Inter`, `Funnel_Display`, `Bitcount_Grid_Double` and `IBM_Plex_Mono`, each with `variable` set to `--font-sans`, `--font-display`, `--font-signal` and `--font-mono`; or self-host the woff2 files in `project/fonts/`. In Tailwind v4, `type-<style>` utilities set a whole style at once (`type-title-1`, `type-data-kpi`, `type-id`); `font-display`, `font-signal`, `font-mono` set the face alone.
- `project/exports/tailwind.preset.js`: the same mapping as a Tailwind v3 preset.
- `project/exports/signal.tokens.json`: DTCG 2025.10 (`color.primitive.*`, `theme.cobalt-{dark|light|floor}.<role>.<variant>` aliasing primitives, plus space, radius, size, duration, easing, typography, shadow).
