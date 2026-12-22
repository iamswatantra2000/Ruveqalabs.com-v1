# Runbook: AI (LLM) outage

**When to use:** AI drafting or the Quality agent fails, times out or gives errors for everyone;
the Anthropic status page shows an incident; the monthly token cap is hit; or the API key leaked.

**How it behaves:** every AI call goes through `ai_gateway` (ADR-005). With AI off, the 8D shows
"AI drafting is switched off here. Write this section yourself." (503 `ai_unavailable`): engineers
keep working by hand, nothing is lost. Traceability, Drift and Supplier quality use no AI.

## Steps

1. Find the cause in the API log (`~/ruveqalabs-backups/api.log`): timeouts, 401 (key), 429/529
   (provider overloaded), or the per-tenant monthly cap (`LLM_MONTHLY_TOKEN_CAP`, 2,000,000).
2. **Provider down or overloaded:** switch AI off so people get the clear message instead of long
   waits: set `LLM_PROVIDER=` (empty) in the live worktree's `.env`, restart the API.
3. **Key revoked or leaked:** follow `rotate-secret.md` for `LLM_API_KEY`.
4. **One tenant at the cap:** leave it; it resets on the 1st. Raise it only with Swatantra's yes (it is cost).
5. Tell users in plain words: "AI drafting is paused; write sections yourself; nothing is lost."

## Verify

- With AI off: an 8D AI button shows the "switched off" message at once, not a spinner.
- After turning it back on (`LLM_PROVIDER=anthropic`, restart): draft one D2 on the demo NCR.
- Run the AI test set (`evals/`) before trusting answers again after a model or prompt change.

## Rollback

Put `LLM_PROVIDER=anthropic` back and restart the API.
