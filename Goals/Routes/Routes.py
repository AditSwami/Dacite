from typing_extensions import Annotated

from fastapi import APIRouter, Depends
from Core.Service.Auth.Auth import get_current_user
from Goals.Models import GoalBase, GoalCreate, GoalUpdate, GoalPublic
from Goals.Service.Service import GoalsService
from Core.Database.Connections.GetConn import dbCon


route = APIRouter(
    prefix="/goals",
    tags=["Goals"],
    dependencies=[Depends(get_current_user)],
    )

def get_goals_service(conn: dbCon) -> GoalsService:
    return GoalsService(conn)

gse = Annotated[GoalsService, Depends(get_goals_service)]
curr_uid = Annotated[int, Depends(get_current_user)]




@route.post("/create", response_model=GoalPublic)
def create_goal(goal: GoalBase, gse: gse, uid: curr_uid):
    g = GoalCreate(
        **goal.model_dump(),
        uid=uid,
    )
    return gse.create_goal(g)

@route.get("/getall", response_model=list[GoalPublic])
def get_goals(gse: gse, uid: curr_uid):
    return gse.get_goals(uid)

@route.get("/get/{goal_id}", response_model=GoalPublic)
def get_goal(goal_id: int, gse: gse, uid: curr_uid):
    return gse.get_goal(goal_id, uid)

@route.put("/update", response_model=GoalPublic)
def update_goal(goal: GoalUpdate, gse: gse, uid: curr_uid):
    return gse.update_goal(goal, uid)

@route.delete("/delete/{goal_id}")
def delete_goal(goal_id: int, gse: gse, uid: curr_uid):
    return gse.delete_goal(goal_id, uid)