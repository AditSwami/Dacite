from typing import Annotated

from fastapi import APIRouter, Depends

from Core.Service.Security.Auth.Auth import get_current_user
from Core.Service.Service import get_service
from Inbox.Model import MessageCreate, MessagePublic
from Inbox.Service.Service import InboxService


route = APIRouter(
    prefix="/inbox",
    tags=["Inbox"],
    dependencies=[Depends(get_current_user)]
    )

service = Depends(get_service(tag="inbox"))

ise = Annotated[InboxService, service]
curr_uid = Annotated[int, Depends(get_current_user)]


@route.post("/create", response_model=MessagePublic)
def create_message(ise: ise, uid: curr_uid, message: MessageCreate):
    return ise.create_message(uid=uid, message=message)
