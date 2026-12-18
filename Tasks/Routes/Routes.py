from typing import Annotated

from fastapi import APIRouter, Depends

from Core.Service.Security.Auth.Auth import get_current_user
import Core.Service.Service as CoreService
from Logs.Models import Log
from Tasks.Service.Service import TaskService


route = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
    dependencies=[Depends(get_current_user)],
    )

service = CoreService.get_service(tag="task")

tse = Annotated[TaskService, Depends(service)]
curr_uid = Annotated[int, Depends(get_current_user)]


@route.post("/complete/{task_id}", response_model=Log)
def complete_task(task_id: int, tse: tse, uid: curr_uid):
    return tse.complete_task(task_id, uid)
