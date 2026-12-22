# Rlabs Studio: design analysis, brand brief and three directions

22 Dec 2026 · Designers team (Maya chairs, Leo, Zara) with the MES team (Rohan, Ingrid, Kavya as stand-in user).
**Status: for Swatantra to pick a direction.** Figma: https://www.figma.com/design/Rh1QdKX2oHnnPDNwBLaf1N (file "Rlabs Studio · Brand directions": one board per direction, light and dark sample screens on one variable collection with six modes). If none fits, Studio continues on today's look (Direction C).
Product: `docs/products/rlabs-studio.md`.

## Swatantra's ask

> "Analyse the current design system over the screens we are using, take help from them, and design a new environment for Rlabs Studio with different colours, logo, brand identity and so on. Else we continue with the current things."

**Done when:**
- Three directions, each with palette, logo, type, shapes and a sample screen, in Figma, light and dark.
- Every colour pair is contrast-checked.
- Signal is untouched.
- Swatantra picks one, or keeps C.

## Decided since (22 Dec 2026; this section wins over the rest of the brief)
- **Colours:** Direction A, Viridian. **Fonts:** Inter and Funnel Display only. **Logo:** Fan out (`design-system/rlabs-studio/logos/`).
- **Shapes and buttons follow the original Ruveqalabs design** (Swatantra), as in `frontend/src/styles/portal.css`:

| Part | Value |
|---|---|
| Buttons | pill, 44 px, Inter 14 semi bold; main button shaded from accent hover to accent; second button outlined; arrow only when it goes to a next step |
| Chips, tabs | pill |
| Fields, steps, rows | radius 12 |
| Cards | radius 16 |
| Citations | radius 6 |
| Decoration | one dotted wash per page: 18 px accent dots fading from the top left (replaces Direction A's grid) |
| Where AI works | question boxes and "Fix it for me" carry the original accent-to-violet edge |

## 1. What today's screens use (analysis)

Read from `frontend/src/styles/{portal,app}.css`, `features/`, `components/` and the memory rules.

| Area | Today | Keep for Studio? |
|---|---|---|
| Base system | Signal, Cobalt brand, copied in unchanged; extensions in `portal.css` / `app.css` | **Keep the rules** (semantic tokens, no raw colours in `src/`, status sacred, iris = AI only). The colours change. |
| Theme | Light by default, pages and cards pure white, dark through a switch | Keep for the engineer studio. The floor helper uses Signal's floor mode (high contrast, 48 px). |
| Decoration | One dotted wash (18 px accent dots fading from the top left) on portal pages; the 8D workspace still has an older soft accent-to-AI gradient wash (`.app-wash`) | **One motif only.** Studio gets its own motif (see each direction); the old gradient wash isn't carried over. |
| Type | Funnel Display (titles), Inter (UI), IBM Plex Mono (IDs and eyebrows, used 98 times), Bitcount Grid (KPIs, 6 uses) | Mono matters even more in Studio (step IDs, variables). Each direction picks its own pairing. |
| Shape | Pills everywhere (`rounded-full` 128×); card radius plus ad-hoc 10/12/14/18/20/22/24 px | **Studio fixes radii to 3 values.** Today's spread is the first thing to clean up. |
| Buttons | Two systems: portal pill buttons, 48 px; workspace "Ink" buttons, radius 7 | One button system per surface: studio 36 px, floor 48 px. |
| Surfaces | Glass bars (blur 24 px) and hairline cards | Glass only on overlays; a graph canvas needs a flat, quiet background. |
| Colour use | Accent text most used (85), then danger (54), success (36), AI (24) | Same meanings. Studio adds **no new meaning colours**; diffs use the brand accent and neutrals, never green/red (status sacred). |
| AI patterns | AI chip, draft-then-decide, citation chip, evidence drawer | **Reuse as is.** Studio adds an "element citation" (cites a step ID). |

**Lessons:**
1. The look is calm and readable, and Swatantra likes it.
2. There's too much drift in radius and button styles.
3. Graphs and code need a flatter, more technical canvas than the glassy portal.
4. Status and AI colours must mean the same thing in both products, or a user who uses both gets confused.

## 2. Brand brief for Studio

- **Who:** MES/process engineers at a desk (1440 px, long sessions), and operators and supervisors on a tablet (1024 px, gloves, glare).
- **Feeling:** a modern engineering workbench. Precise, fast, quiet. It should feel like the opposite of old desktop MES tools: no grey dialog boxes and no wall of tabs.
- **Relation to Ruveqalabs:** a product in the family, not a new company. It says "Rlabs Studio by Ruveqalabs". Status colours, AI violet and the AI patterns stay shared; brand colour, logo, type and motif are Studio's own.
- **Hard rules (from Signal and Swatantra):**
  - Semantic tokens only.
  - Status hues only for status; iris only for AI.
  - One primary action per view.
  - 48 px floor targets.
  - One decorative motif per screen.
  - No sparkle icons.
  - Light pages pure white.
  - Figma first, code after approval.
- **Where it lives in code (after approval):** a new package `design-system/rlabs-studio/` (tokens.css + tokens.json), imported only under `/studio`. It sits next to Signal and never edits it. Raw colour values live only in that package, as with Signal, so `make web-check` still passes.

## 3. The three directions

Palettes are built in OKLCH on Signal's lightness steps, with contrast computed (`check` column below).

### A · Viridian Workbench
- **Idea:** a blueprint-calm engineering bench. A deep teal on cool slate neutrals, as precise as a drawing table.
- **Accent ramp (hue 190):** 50 #EBFBF9 · 100 #CCF7F3 · 200 #91F0EA · 300 #62DBD4 · 400 #3DBCB5 · 500 #269C96 · **600 #1F807B** · 700 #1E6662 · 800 #1D4D4A · 900 #193533 · 950 #122120
- **Neutrals (cool slate, hue 235):** 50 #EFF8FE · 100 #E6EEF4 · 200 #D5DEE3 · 300 #BDC6CB · 400 #9FA8AD · 500 #828A8F · 600 #6A7176 · 700 #535B5F · 800 #3E4549 · 900 #293034 · 950 #191F23
- **Light:** accent #1F807B, text on it white (4.74), accent text #1E6662 on white (6.70). **Dark:** accent #3DBCB5 with dark text (7.18), canvas #191F23.
- **Logo:** "node R". The letter R is drawn as a tiny process graph: three nodes joined by two edges and a branch. Wordmark "rlabs studio" in lowercase, with "studio" in the accent.
- **Type:** Geist (UI and titles) + Geist Mono (IDs, variables). Both are free under the SIL Open Font License.
- **Shapes:** radius 4 / 8 / 12; square-ish nodes; edges 1.5 px.
- **Motif:** a faint 24 px grid on the canvas only (a drawing sheet), fading at the edges.
- **Watch:** teal sits between success green and info blue, so status chips always show icon + word (already a Signal rule).

### B · Fuchsia Forge
- **Idea:** bold and creative, "a studio, not a system". Magenta on warm stone neutrals; confident and unmistakable next to every grey MES tool.
- **Accent ramp (hue 352):** 50 #FBF5F7 · 100 #F7E8EE · 200 #F3D2DF · 300 #F3ACCA · 400 #F572B2 · 500 #DD4796 · **600 #BE287C** · 700 #992063 · 800 #711F4A · 900 #4C1A33 · 950 #2F1320
- **Neutrals (warm stone, hue 55):** 50 #FCF5F1 · 100 #F2EBE7 · 200 #E2DBD6 · 300 #C9C2BE · 400 #ABA5A0 · 500 #8E8883 · 600 #756F6B · 700 #5E5854 · 800 #48423F · 900 #332E2A · 950 #221D1A
- **Light:** accent #BE287C, white text (5.55), accent text #992063 on white (7.66). **Dark:** accent #F572B2 with dark text (6.30).
- **Logo:** "step stack". Three offset rounded bars form a stair, or an S: steps of a process. Wordmark in Space Grotesk Bold.
- **Type:** Space Grotesk (titles) + Inter (UI) + JetBrains Mono (IDs). All free under the SIL Open Font License.
- **Shapes:** radius 6 / 10 / 16; pill only for chips.
- **Motif:** one diagonal band of accent at 6% on empty states and the home screen only.
- **Watch:** magenta sits 30° from danger red. Danger keeps its icon + word, and the accent is never used for alerts. Kavya's first reaction: "it looks new, not like the old MES". Ingrid's: "loud for a 10-hour shift". Dark mode tones it down.

### C · Cobalt Studio (the "continue with current" option)
- **Idea:** same family colours as Ruveqalabs (Signal Cobalt, tokens unchanged). Studio is set apart by logo, type use and the graph motif, not by colour.
- **Palette:** Signal's own semantic tokens (accent #3667DA light / #79A4FE dark). Nothing new.
- **Logo:** "Rlabs" in the Ruveqalabs wordmark style (Helvetica Neue Bold) + "Studio" Thin, with a small bracket-and-dot mark.
- **Type:** Funnel Display + Inter + IBM Plex Mono, as today.
- **Shapes:** Signal radii (6 / 8 / 12), but with the radius drift above cleaned up.
- **Motif:** the existing dotted wash.
- **Watch:** cheapest and most consistent, but it doesn't feel like a new product, which was the point of the ask.

### Contrast, computed (WCAG; text needs 4.5, UI parts 3.0)

| Pair | A | B | C |
|---|---|---|---|
| light: white text on accent | 4.74 | 5.55 | 5.14 |
| light: accent text on white | 6.70 | 7.66 | 7.29 |
| light: accent text on accent-subtle | 6.29 | 7.12 | 6.80 |
| light: muted text on white | 4.96 | 4.95 | 4.99 |
| dark: dark text on accent | 7.18 | 6.30 | 6.73 |
| dark: accent text on canvas | 9.99 | 9.19 | 9.48 |
| dark: muted text on canvas | 6.88 | 6.85 | 6.80 |

All pass. Status (green/amber/red/blue) and AI (iris) keep Signal's verified values in every direction.

## 4. Studio components (same list in every direction)

- Process canvas
- Step node (kinds told apart by **icon and shape, not colour**: scan, measure, check, decision, MES action, screen, end)
- Labelled edge (fail paths dashed)
- Outline tree
- Explain panel (draft-then-decide with element citations)
- Finding row (uses status colours, since a finding is a process status)
- **Diff viewer** (graph + text; added = accent tint with "+", removed = sunken with strike and "−"; never green/red)
- Verify checklist (7 checks)
- Replay result
- Change request card with approval timeline
- Shortcut card (prepared transactions + one confirm)
- Floor helper card (why stopped + next step, floor mode)
- MES connection chip

## 5. Recommendation (Maya), disagreements visible

- **Maya and Leo:** A, Viridian Workbench. It's new and calm, it fits long engineering sessions, and its graph-R logo says what the product does.
- **Zara:** B. It's the most memorable in a demo, and the brief asked for something clearly different.
- **Ingrid:** A or C. She wants nothing loud on the floor.
- **Kavya:** B for the studio, but floor screens must stay calm in any direction.

Swatantra picks. Figma for the picked direction then gets the full component library and the six sample screens.
