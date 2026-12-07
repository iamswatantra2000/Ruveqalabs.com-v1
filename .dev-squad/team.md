# Dev squad roster (Ruveqalabs)

The figma-dev-squad plugin defines four seats. Ruveqalabs adds a fifth, defined in this repo so it survives plugin updates.

| Seat | Agent | Owns | Brief |
|---|---|---|---|
| 1 | Kabir, Tech Lead | stack, tokens, build plan | plugin `agents/tech-lead.md` |
| 2 | Nisha, Component Engineer | component library | plugin `agents/component-engineer.md` |
| 3 | Rohan, Screen & Interaction Engineer | screens, routing, states, mock layer wiring | plugin `agents/screen-engineer.md` |
| 4 | Ira, Fidelity & Quality Engineer | visual diff, a11y, performance, sign-off | plugin `agents/qa-engineer.md` |
| **5** | **Tanvi, MES Data Engineer** (hired 7 Dec 2026) | realistic fake MES data, plant export files, broken import fixtures, answer keys, eval cases | `.claude/agents/mes-data-engineer.md` |

## Where Tanvi plugs in
- **Before ④ SCREENS:** supplies the demo plant data, so Rohan's mock layer shows real-looking numbers, not placeholder rows.
- **Slice 1 (import):** the demo workbook and the broken variants are the test fixtures for upload, mapping and validation.
- **Slices 2–3:** answer keys become known-answer tests (suspect range; press force, die T-42, OP29 top 3; ML-8815 not a cause).
- **Slice 4:** scenarios become eval cases in `evals/cases/`.
- **⑤ FIDELITY / Ira:** e2e and capstone tests run on Tanvi's data.
- Rule: Tanvi never edits app code; Rohan and the backend own their code, Tanvi owns `database/seeds/` and `evals/cases/`.
