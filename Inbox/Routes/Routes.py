from typing import Annotated

from fastapi import APIRouter, Depends

from Core.Service.Security.Auth.Auth import get_current_user
from Core.Service.Service import get_service
from Inbox.Model import InboxCreate
from Inbox.Service.Service import InboxService


route = APIRouter(
    prefix="/inbox",
    tags=["Inbox"],
    dependencies=[Depends(get_current_user)]
    )

service = Depends(get_service(tag="inbox"))

ise = Annotated[InboxService, service]


route.post("/create")
def create_message(ise: ise, message: InboxCreate):
    pass