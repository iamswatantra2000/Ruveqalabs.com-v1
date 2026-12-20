"""HTTP routes for the ask module: the Quality agent and Traceability (ADR-016, ADR-017).
Nothing here changes a plant record."""

import uuid
from dataclasses import asdict, replace
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response
from pydantic_core import to_jsonable_python

from app.core.deps import ClientIpDep, SessionsDep
from app.core.permissions import VIEW_NCRS, Action
from app.modules.ask import reader, service, sheet
from app.modules.ask.schemas import (
    AnswerIn,
    AnswerOut,
    ChatOut,
    Day,
    NextOut,
    Question,
    ReadIn,
    ReadOut,
    RecordsOut,
    SourceOut,
    StartOut,
    SuggestionOut,
    TellIn,
    ToldOut,
    TurnOut,
    Value,
)
from app.modules.identity.service import Actor, require, require_any

router = APIRouter(prefix="/ask", tags=["ask"])

Asker = Annotated[Actor, Depends(require(Action.ASK_MES))]
Viewer = Annotated[Actor, Depends(require_any(*VIEW_NCRS))]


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
    """Reads a typed question as one of the six, or as one about quality. It never answers."""
    b = body.last
    last = reader.Last(b.question, b.value, b.first, b.last, b.said) if b else None
    found = await service.read(sessions, actor, body.plant_id, body.text, last)
    out = ReadOut.model_validate(asdict(found))
    if not out.question and not out.talk:
        may = await service.instead(sessions, actor, body.plant_id, body.text, last)
        out.next = [NextOut.model_validate(asdict(n)) for n in may]
    if body.chat and (not out.question or out.need):  # otherwise the answer is what is kept
        at = service.At(body.chat.id, body.chat.n)
        outcome = "need" if out.question else "cant"
        read = out.model_dump(mode="json", by_alias=True)
        await service.save(sessions, actor, body.plant_id, at, body.text, outcome, read)
    return out


@router.get("/answer")
async def answer(
    plant_id: uuid.UUID, ask: AskDep, actor: Asker, sessions: SessionsDep
) -> AnswerOut:
    return AnswerOut.model_validate(asdict(await service.answer(sessions, actor, plant_id, ask)))


@router.post("/answer")
async def answer_in_chat(body: AnswerIn, actor: Asker, sessions: SessionsDep) -> AnswerOut:
    """The same answer, kept in the person's chat."""
    ask = service.Ask.of(body.question, body.value, body.first, body.last)
    ask = replace(ask, latest=body.latest and ask.question == "failures")
    found = await service.answer(sessions, actor, body.plant_id, ask)
    out = AnswerOut.model_validate(asdict(found))
    read = {"question": ask.question, "value": found.value, "from": ask.first, "to": ask.last}
    await service.save(
        sessions,
        actor,
        body.plant_id,
        service.At(body.chat.id, body.chat.n),
        body.text,
        "done",
        to_jsonable_python(read),
        out.model_dump(mode="json", by_alias=True),
    )
    return out


@router.post("/tell")
async def tell(body: TellIn, actor: Asker, viewer: Viewer, sessions: SessionsDep) -> ToldOut:
    """Answers a question about quality from the plant's NCRs, 8Ds and actions and the guides."""
    actor.check_plant(body.plant_id)
    found = await service.tell(sessions, viewer, body.plant_id, body.text, body.about)
    data = asdict(found)
    data["sources"] = [{k: x[k] for k in SourceOut.model_fields} for x in data["sources"]]
    out = ToldOut.model_validate(data)
    await service.save(
        sessions,
        actor,
        body.plant_id,
        service.At(body.chat.id, body.chat.n),
        body.text,
        "done",
        {"question": reader.QUALITY, "value": body.about, "from": None, "to": None},
        out.model_dump(mode="json", by_alias=True),
    )
    return out


@router.get("/suggest")
async def suggest(
    plant_id: uuid.UUID,
    text: Annotated[str, Query(max_length=80)],
    actor: Asker,
    sessions: SessionsDep,
) -> list[SuggestionOut]:
    found = await service.suggest(sessions, actor, plant_id, text)
    return [SuggestionOut(label=label, value=value) for label, value in found]


@router.get("/chats")
async def chats(plant_id: uuid.UUID, actor: Asker, sessions: SessionsDep) -> list[ChatOut]:
    """The signed-in person's own chats, the last used first."""
    return [
        ChatOut.model_validate(asdict(c)) for c in await service.chats(sessions, actor, plant_id)
    ]


@router.get("/chats/{chat_id}")
async def chat(chat_id: uuid.UUID, actor: Asker, sessions: SessionsDep) -> list[TurnOut]:
    return [TurnOut.model_validate(asdict(t)) for t in await service.chat(sessions, actor, chat_id)]


@router.delete("/chats/{chat_id}", status_code=204)
async def delete_chat(chat_id: uuid.UUID, actor: Asker, sessions: SessionsDep) -> None:
    await service.delete_chat(sessions, actor, chat_id)


@router.get("/answer/file")
async def download(
    plant_id: uuid.UUID, ask: AskDep, actor: Asker, sessions: SessionsDep, ip: ClientIpDep
) -> Response:
    """The answer's whole list as an Excel file."""
    file = await service.download(sessions, actor, plant_id, ask, ip=ip)
    headers = {
        "content-disposition": f'attachment; filename="{file.name}"',
        "cache-control": "no-store",
    }
    return Response(file.data, media_type=sheet.TYPE, headers=headers)


@router.get("/answer/records")
async def records(
    plant_id: uuid.UUID,
    ask: AskDep,
    actor: Asker,
    sessions: SessionsDep,
    offset: Annotated[int, Query(ge=0, le=100_000_000)] = 0,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    place: Annotated[str | None, Query(max_length=80)] = None,
) -> RecordsOut:
    """More of the answer's records, for the questions whose answer is a list. `place`: only the
    parts that are there now."""
    rows = await service.records(
        sessions, actor, plant_id, ask, limit=limit, offset=offset, place=place
    )
    return RecordsOut.model_validate({"rows": [asdict(r) for r in rows]})
