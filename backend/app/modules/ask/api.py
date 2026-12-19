"""HTTP routes for the ask module: Traceability Q&A (ADR-016). Read only."""

import uuid
from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.deps import SessionsDep
from app.core.permissions import Action
from app.modules.ask import reader, service
from app.modules.ask.schemas import (
    AnswerOut,
    Day,
    Question,
    ReadIn,
    ReadOut,
    RecordsOut,
    StartOut,
    Value,
)
from app.modules.identity.service import Actor, require

router = APIRouter(prefix="/ask", tags=["ask"])

Asker = Annotated[Actor, Depends(require(Action.ASK_MES))]


def asked(
    question: Question,
    value: Value = "",
    first: Annotated[Day | None, Query(alias="from")] = None,
    last: Annotated[Day | None, Query(alias="to")] = None,
) -> service.Ask:
    return service.Ask.of(question, value, first, last)


AskDep = Annotated[service.Ask, Depends(asked)]


@router.get("")
async def start(plant_id: uuid.UUID, actor: Asker, sessions: SessionsDep) -> StartOut:
    return StartOut.model_validate(asdict(await service.start(sessions, actor, plant_id)))


@router.post("/read")
async def read(body: ReadIn, actor: Asker, sessions: SessionsDep) -> ReadOut:
    """Reads a typed question as one of the six. The AI picks; it never answers."""
    b = body.last
    last = reader.Last(b.question, b.value, b.first, b.last) if b else None
    found = await service.read(sessions, actor, body.plant_id, body.text, last)
    return ReadOut.model_validate(asdict(found))


@router.get("/answer")
async def answer(
    plant_id: uuid.UUID, ask: AskDep, actor: Asker, sessions: SessionsDep
) -> AnswerOut:
    return AnswerOut.model_validate(asdict(await service.answer(sessions, actor, plant_id, ask)))


@router.get("/answer/records")
async def records(
    plant_id: uuid.UUID,
    ask: AskDep,
    actor: Asker,
    sessions: SessionsDep,
    offset: Annotated[int, Query(ge=0, le=100_000_000)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> RecordsOut:
    """More of the answer's records, for the questions whose answer is a list."""
    rows = await service.records(sessions, actor, plant_id, ask, limit=limit, offset=offset)
    return RecordsOut.model_validate({"rows": [asdict(r) for r in rows]})
