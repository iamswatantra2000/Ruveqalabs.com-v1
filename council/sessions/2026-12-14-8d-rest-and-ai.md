# Architects session · 14 Dec 2026 · the rest of the 8D app, and where AI thinks

Seats: Vikram (chair), Kiran, Elena. Asked by Swatantra: "start developing the rest of the 8D
report application; implement AI where it has to think."

## Frame (Vikram)
Built: sign-in, dashboard, Quality hub, guided Raise-an-NCR with MES import, suspect-range trace,
containment + floor tasks (Slices 0–2). Empty shells: `eightd`, `capa`, `export`, `ask`,
`documents`, `ai_gateway` (7–9 lines each). The Find cause and Write 8D screens are static
previews. No LLM key is configured. Gate 4 is 6 Jan 2027; we are ~8 days ahead of the slice plan.

A good decision: AI only where judgement is needed, numbers always from code, every AI sentence
cited to a stored finding, nothing enters the 8D without a person accepting it.

## Where AI thinks, and where it must not

| 8D step | Who does it | Why |
|---|---|---|
| D1 Team | people | a choice, not a judgement call AI can make |
| D2 Problem (5W2H) | **AI drafts the words**, code fills the numbers | turns complaint + trace facts into a clear statement |
| D3 Containment | code (done) | suspect range is a rule, not a guess |
| Find cause ranking | **code** (good-vs-bad comparison, change timeline) | numbers must be reproducible and testable |
| D4 Root cause | **AI reasons**: links ranked factors into a cause chain for *why it happened* and *why it escaped*, drafts the 5-Why, says what evidence is missing, rejects correlated non-causes (ML-8815) | the one place that needs real thinking |
| D5 Corrective actions | **AI proposes** one occurrence + one detection action per accepted cause | needs judgement; person picks |
| D6 Implement + verify | people + code (post-fix parts in limit) | evidence check is arithmetic |
| D7 Prevent recurrence | **AI suggests** PFMEA / control-plan / work-instruction updates and other lines with the same die or process | judgement; later slice |
| D8 Close | people | approval and recognition are human |
| Before approval | **AI reviewer**: "does the cause explain all 14 parts? is the escape point addressed? any action without an owner?" | cheap, catches gaps a tired QE misses |
| Ask the MES | AI writes SQL over 6 safe views, validator runs it | slice 6, may slip past Gate 4 |

## Positions
- **Vikram:** plain Python pipeline in `ai_gateway` (D-001), structured JSON output validated
  against a schema, a code citation check that drops any sentence not pointing at a stored
  finding, `llm_calls` table for trace + cost. A strong model for D4/D5/review, a small one for
  D2 wording. A fake provider so tests and evals run offline. Risk: one-shot drafts may miss the
  eval target; then add a second "critique and repair" pass, not an agent framework.
- **Kiran:** order = Find cause (code) → D4 draft → D2 + D5 → reviewer → approve/CAPA/export →
  D7 suggestions → Ask. Thinnest AI slice is **D4 alone** on BRK-220, cited, scored by the eval
  set. D7 is new vs D-001 (which kept D6–D8 human); keep it after Gate 4 unless there is time.
- **Elena:** before any call leaves the Mac: operator and employee IDs replaced with tokens,
  customer names masked; provider with no training on inputs and no retention; per-tenant
  monthly cost cap and an AI-off switch per tenant; every accept / edit / delete of an AI
  sentence goes to the audit trail with the model name. AI never changes a record's state.

## Disagreement left visible
- Kiran wants D2 drafted by AI in the first AI slice (the demo needs it); Vikram says D2 is
  mostly template + numbers and AI adds little. Recommendation: D4 first, D2 in the next pass.
- Elena would rather start with a provider in an India region; Vikram says the direct API is
  fastest to build on and the gateway makes switching a config change. Swatantra decides.

## Recommendation
1. Slice 3 Find cause (code only) this week.
2. Slice 4a: AI D4 root cause, cited, with the eval set gating it. Then 4b: D2 + D5 + reviewer.
3. Slice 5 approve / CAPA / export. Slice 6 Ask the MES if time allows. D7 after Gate 4.

Waiting on Swatantra: LLM provider, and whether this order stands.
