# Screens · Quality Intelligence dashboard

**Figma:** https://www.figma.com/design/LxUhVPPO3S4NB4lGIu3ASV — page "Quality Intelligence · dashboard rethink"
**HTML prototype (clickable states + theme):** `prototype/index.html` (serve the repo root, e.g. the `design-proto` entry in `.claude/launch.json`)

| Frame | Light | Dark |
|---|---|---|
| A · Briefing · Normal (recommended) | 4:6 | 9:357 |
| B · Line view · Normal | 7:68 | 9:499 |
| C · One focus · Normal | 7:373 | 9:714 |
| A · All clear | 8:183 | 9:894 |
| A · Loading (agent progress) | 8:384 | 9:1021 |
| A · Stale MES data | 8:611 | 9:1183 |
| A · No NCR access | 8:815 | 9:1333 |

Components (frame "QI components"): `QI/Button` 3:55 (Primary/Ghost × md 48 / sm 44), `QI/Chip` 3:74
(Danger, Warning, Success, Info, Neutral, AI), `QI/Citation` 3:75, `QI/Queue row` 3:78,
`QI/Dotted wash` 9:333. Variables: collection "Semantic" (Signal Cobalt, modes Light/Dark), 35 colours.
Dark frames are the light frames with the collection set to Dark: nothing is redrawn.

## Crit (rubric, 1–5) · Direction A
| Area | Score | Note |
|---|---|---|
| Decision clarity | 5 | Headline answers "is my plant OK"; one primary; the top row is the riskiest NCR. |
| Evidence and trust | 4 | AI card has draft chip, 3 citations, confidence bars + word, "Not useful". Evidence drawer not drawn here (exists in 8D app). |
| Hierarchy | 5 | 5 groups: headline, pulse, needs-you + pattern, freshness, tools. |
| States | 5 | All clear, loading, stale, no access, light + dark. |
| Accessibility | 4 | Signal pairs only; 44–48 px targets; status = dot + word. Dotted wash sits under the eyebrow at ~0.5 × 32% alpha: check on a real plant screen. |
| Consistency | 5 | Audit: 0 unbound colours across all 14 frames. |
| Context fit | 4 | 1440 desktop drawn; 1024 tablet handled in the prototype (right column drops under), not drawn in Figma. |
| Sellability | 5 | "529 parts not contained" and a die-change pattern on the first screen. |

## Metrics the backend needs (for Aman / Sara)
Open NCR count + weekly series; suspect parts not contained (sum over open containments);
median days to close an 8D (8-week series); customer escapes 30 d; per-line PPM 14 d (B only);
last MES import time and today's record count; pattern finder output with citations (AI, later slice).
