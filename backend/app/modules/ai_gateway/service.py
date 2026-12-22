"""Public interface of the ai_gateway module; the only thing other modules may import.

Every LLM call in the product goes through `structured()` (D-001: a plain Python pipeline, no
agent framework). It:
- refuses when AI is off or the tenant's monthly token cap is spent (503 / 429),
- gets JSON back through structured outputs (output_config.format, the caller's schema), with
  adaptive thinking; Opus calls carry the server-side refusal fallback,
- records every call, ok or not, in `llm_calls` (insert-only) with model, tokens and latency,
- never holds a database transaction open while the model thinks.

Callers mask personal data before calling (eightd.service does); the gateway stores what it sent.
"""

import json
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

import anthropic

from app.core.config import get_settings
from app.core.db import Sessions, tenant_transaction
from app.core.errors import AppError
from app.core.tenancy import TenantContext
from app.modules.ai_gateway import repository
from app.modules.ai_gateway.models import LlmCall

FALLBACK_BETA = "server-side-fallback-2026-07-01"

AI_OFF = AppError(
    503, "ai_unavailable", "AI drafting is switched off here. Write this section yourself."
)
OVER_CAP = AppError(
    429, "ai_cap_reached", "This workspace has used its AI allowance for the month."
)


@dataclass(frozen=True, slots=True)
class Answer:
    data: dict[str, Any]
    model: str
    input_tokens: int
    output_tokens: int


def available() -> bool:
    s = get_settings()
    return s.llm_provider == "fake" or (s.llm_provider == "anthropic" and bool(s.llm_api_key))


def request_body(
    *, system: str, prompt: str, schema: dict[str, Any], fast: bool = False, max_tokens: int = 16000
) -> dict[str, Any]:
    """The Messages API request every structured call sends (also used by the AI evals, so they
    test exactly what the app sends)."""
    s = get_settings()
    body: dict[str, Any] = {
        "model": s.llm_model_fast if fast else s.llm_model,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": prompt}],
        "thinking": {"type": "adaptive"},
        "output_config": {
            "effort": "low" if fast else "high",
            "format": {"type": "json_schema", "schema": schema},
        },
    }
    if not fast:  # Haiku has no server-side fallback
        body |= {"betas": [FALLBACK_BETA], "fallbacks": "default"}
    return body


async def structured(
    sessions: Sessions,
    ctx: TenantContext,
    *,
    plant_id: uuid.UUID,
    user_id: uuid.UUID,
    entity_id: uuid.UUID | None,
    purpose: str,
    system: str,
    prompt: str,
    schema: dict[str, Any],
    fast: bool = False,
    fake: Callable[[], dict[str, Any]] | None = None,
    max_tokens: int = 16000,
    within: int | None = None,
) -> Answer:
    """One structured-output call; returns the parsed JSON as `data`. `within`: seconds in all,
    with no retry, for a call someone is watching."""
    s = get_settings()
    if not available():
        raise AI_OFF
    month = datetime.now(UTC).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    async with tenant_transaction(sessions, ctx) as db:
        if await repository.tokens_since(db, month) >= s.llm_monthly_token_cap:
            raise OVER_CAP
    body = request_body(
        system=system, prompt=prompt, schema=schema, fast=fast, max_tokens=max_tokens
    )
    model = body["model"]
    started = time.monotonic()
    status, data, error, usage = "ok", None, None, {"input_tokens": 0, "output_tokens": 0}
    provider = s.llm_provider
    try:
        if provider == "fake":
            if fake is None:
                raise RuntimeError("no fake answer for this purpose")
            data, model = fake(), "fake"
        else:
            client = anthropic.AsyncAnthropic(
                api_key=s.llm_api_key,
                timeout=float(within or s.llm_timeout_seconds),
                max_retries=0 if within else 2,
            )
            resp = await client.beta.messages.create(**body)
            model = resp.model
            usage = {
                "input_tokens": resp.usage.input_tokens,
                "output_tokens": resp.usage.output_tokens,
            }
            if resp.stop_reason == "refusal":
                cat = resp.stop_details.category if resp.stop_details else None
                status, error = "refused", f"model declined (category={cat})"
            elif resp.stop_reason == "max_tokens":
                status, error = "error", "answer cut off at max_tokens"
            else:
                text = next((b.text for b in resp.content if b.type == "text"), None)
                if text is None:
                    status, error = "error", "no text block in the answer"
                else:
                    data = json.loads(text)
    except anthropic.APIStatusError as exc:
        status, error = "error", f"provider HTTP {exc.status_code}: {str(exc)[:900]}"
    except anthropic.APIConnectionError as exc:
        status, error = "error", f"provider unreachable: {exc}"
    except (RuntimeError, json.JSONDecodeError) as exc:
        status, error = "error", str(exc)[:1000]
    latency = int((time.monotonic() - started) * 1000)
    async with tenant_transaction(sessions, ctx) as db:
        await repository.insert(
            db,
            LlmCall(
                tenant_id=ctx.tenant_id,
                plant_id=plant_id,
                user_id=user_id,
                entity_id=entity_id,
                purpose=purpose,
                provider=provider,
                model=model,
                status=status,
                input_tokens=int(usage.get("input_tokens", 0)),
                output_tokens=int(usage.get("output_tokens", 0)),
                latency_ms=latency,
                request={"system": system, "prompt": prompt, "schema": schema},
                response=data,
                error=error,
            ),
        )
    if data is None:
        raise AppError(
            502, "ai_failed", "The AI draft didn't come back. Try again, or write it yourself."
        )
    return Answer(
        data, model, int(usage.get("input_tokens", 0)), int(usage.get("output_tokens", 0))
    )
