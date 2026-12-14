"""SQL for the ai_gateway module's own table (tenant-scoped)."""

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.ai_gateway.models import LlmCall


async def insert(session: AsyncSession, call: LlmCall) -> None:
    session.add(call)
    await session.flush()


async def tokens_since(session: AsyncSession, since: datetime) -> int:
    """Tokens used by the current tenant (RLS) since `since`."""
    total = await session.scalar(
        select(func.coalesce(func.sum(LlmCall.input_tokens + LlmCall.output_tokens), 0)).where(
            LlmCall.created_at >= since
        )
    )
    return int(total or 0)
