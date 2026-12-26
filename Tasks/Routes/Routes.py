from typing import Annotated

from fastapi import APIRouter, Depends

from Core.Service.Security.Auth.Auth import get_current_user
import Core.Service.Service as CoreService
from Logs.Models import Log
from Tasks.Service.Service import TaskService
import Tasks.Models as models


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

@route.get("/get/todays", response_model=list[models.Task])
def get_todays_tasks(tse: tse, uid: curr_uid):
    return tse.get_todays_tasks(uid)

@route.get("/get/forGoal/{gid}")
def get_goals_tasks(tse: tse, uid: curr_uid, gid: int):
    print()
