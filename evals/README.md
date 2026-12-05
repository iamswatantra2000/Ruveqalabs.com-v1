# evals

AI eval set and runner for the investigation and 8D draft flows.

## Layout
- `cases/` — replayed cases (target: 30), each with inputs, expected root cause and expected citations.
- `runner/` — runs cases through `ai_gateway`, scores them, writes a report.
- `reports/` — recorded scores per release (committed, so regressions are visible).

## Rules
- Gate: correct root cause in the top 3 for ≥ 8 of 10 replayed cases; 100% citation coverage on shown sentences.
- A release's eval score must not drop below the previous release.
- Cases use fake data only.
