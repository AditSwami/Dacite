from typing import Annotated

from fastapi import APIRouter, Depends

from Core.Service.Security.Auth.Auth import get_current_user
from Core.Service.Service import get_service
from Inbox.Model import MessageCreate, MessagePublic, MessageUpdate
from Inbox.Service.Service import InboxService
from Tasks.Models import Task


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

@route.get("/get/{message_id}", response_model=MessagePublic)
def get_message(ise: ise, uid: curr_uid, message_id: int):
    return ise.get_message(uid=uid, message_id=message_id)

@route.get("/getAll", response_model=list[MessagePublic])
def get_all_messages(ise: ise, uid: curr_uid):
    return ise.get_all_messages(uid=uid)

@route.post("/accept", response_model=Task)
def accept_message(ise: ise, uid: curr_uid, message: MessagePublic):
    return ise.accept_message(uid=uid, message=message)

@route.post("/markUnread/{message_id}")
def mark_unread(ise: ise, uid: curr_uid, message_id: int):
    return ise.mark_unread(uid=uid, message_id=message_id)

@route.put("/update", response_model=MessagePublic)
def update_message(ise: ise, uid: curr_uid, message: MessageUpdate):
    return ise.update_message(uid=uid, message=message)

@route.delete("/delete/{message_id}")
def delete_messsage(ise: ise, uid: curr_uid, message_id: int):
    return ise.delete_message(uid=uid, message_id=message_id)
