"""HTTP routes for the waitlist module. Public: no session needed."""

from fastapi import APIRouter, Response, status

from app.core.deps import ClientIpDep, RedisDep, SessionsDep
from app.modules.waitlist import service
from app.modules.waitlist.schemas import WaitlistJoin, WaitlistOut

router = APIRouter(prefix="/waitlist", tags=["waitlist"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def join_waitlist(
    body: WaitlistJoin, response: Response, sessions: SessionsDep, redis: RedisDep, ip: ClientIpDep
) -> WaitlistOut:
    t = await service.join(sessions, redis, email=body.email, role=body.role, ip=ip)
    if t.already_joined:
        response.status_code = status.HTTP_200_OK
    return WaitlistOut(ticket=t.ticket, position=t.position, already_joined=t.already_joined)
