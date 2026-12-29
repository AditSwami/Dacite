from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import AwareDatetime

from Core.Service.Security.Auth.Auth import get_current_user
import Core.Service.Service as CoreService
from Core.Service.TimeZone import UserTimeZone
from Logs.Models import DateMap, Log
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


@route.post("/complete/{task_id}", response_model=DateMap)
def complete_task(task_id: int, tse: tse, uid: curr_uid, timezone: UserTimeZone = "UTC"):
    """`timezone` is the user's, so the returned date is the day they see."""
    return tse.complete_task(task_id, uid, timezone)

@route.post("/create")
def create_task(tse: tse, uid: curr_uid, task: models.TaskCreate):
    return tse.create_task(task=task, uid=uid)

@route.get("/get/todays", response_model=list[models.Task])
def get_todays_tasks(tse: tse, uid: curr_uid, start: AwareDatetime, end: AwareDatetime):
    """`start` and `end` are the user's day, which only the app knows. Both must include a timezone."""
    return tse.get_todays_tasks(uid, start, end)

@route.get("/get/forGoal/{gid}")
def get_goals_tasks(tse: tse, uid: curr_uid, gid: int):
    return tse.get_goal_tasks(uid=uid, goal_id=gid)

@route.put("/undoComplete/{tid}")
def undo_complete(tse: tse, uid: curr_uid, tid: int):
    return tse.undo_complete(task_id=tid, uid=uid)

@route.put("/update")
def update_goal(tse: tse, uid: curr_uid, task: models.TaskUpdate):
    return tse.update_task(uid=uid, task=task)

@route.delete("/delete/{tid}")
def delete_goal(tse: tse, uid: curr_uid, tid: int):
    return tse.delete_task(uid=uid, task_id=tid)
