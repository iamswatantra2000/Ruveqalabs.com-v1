# Typefaces

Signal uses four faces, each with one job. Never swap them between jobs.

- **Funnel Display** (`--font-display`): display and titles (`display`, `title-1` to `title-3` and their `floor-*` versions), `floor-data-kpi`, and the wordmark. Never body text, labels or tables.
- **Inter** (`--font-sans`): all UI text, body, labels, captions and table data, with tabular figures (`tnum`, `cv11`) on.
- **Bitcount Grid Double** (`--font-signal`): numbers that are the signal, i.e. `data-kpi` tile values and `signal-numeral` live counters (suspect parts, parts above USL). Figures and short units only, 22 px and up, never in sentences, tables, buttons or the `floor` theme.
- **IBM Plex Mono** (`--font-mono`): identifiers (`id`: NCR, complaint, serial, lot, die, station) and generated MES queries (`code`).

All four are SIL OFL 1.1, shipped as latin woff2 in `fonts/`. In Next.js load them with `next/font/google` (`Inter`, `Funnel_Display`, `Bitcount_Grid_Double`, `IBM_Plex_Mono`) and set their `variable` to `--font-sans`, `--font-display`, `--font-signal` and `--font-mono`.
