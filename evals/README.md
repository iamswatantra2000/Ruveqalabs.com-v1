# evals

AI eval set and runner for the investigation and 8D draft flows.

## Layout
- `cases/` — 30 cases. `001` is the full BRK-220 demo plant (needs the database; no automatic
  runner yet, checked by hand against its answer key); `002`–`030` are
  simulated plants (`"kind": "sim"`), each with one planted cause and its expected answer, written
  from the planted cause. Regenerate with `python3 evals/runner/make_cases.py`.
- `runner/` — `rank_cases.py` scores Find cause on the simulated cases (code only, no AI, ~2 s;
  also in CI as `backend/tests/unit/test_eval_cases.py`); `ask_*.py` score the Quality agent with
  the real model; `ai_d4.py` scores the AI's D4 root-cause draft on the simulated cases with the
  real model, through the app's own prompt, request and check (about $0.02 a case, not in CI).
  `cd backend && uv run python ../evals/runner/rank_cases.py --out ../evals/reports/find-cause.md`
  `cd backend && uv run python ../evals/runner/ai_d4.py --out ../evals/reports/ai-d4.md`
- `reports/` — recorded scores per release (committed, so regressions are visible).

## Rules
- Gate: correct root cause in the top 3 for ≥ 8 of 10 replayed cases; 100% citation coverage on shown sentences.
- A release's eval score must not drop below the previous release.
- Cases use fake data only.
