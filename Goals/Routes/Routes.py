from typing_extensions import Annotated

from fastapi import APIRouter, Depends
from Goals.Models import GoalCreate, GoalUpdate, Goal
from Goals.Service.Service import GoalsService
from Core.Database.Connections.GetConn import dbCon


route = APIRouter(prefix="/goals", tags=["Goals"])

def get_goals_service(conn: dbCon) -> GoalsService:
    return GoalsService(conn)

gse = Annotated[GoalsService, Depends(get_goals_service)]




@route.post("/create", response_model=Goal)
def create_goal(goal: GoalCreate, gse: gse):
    return gse.create_goal(goal)

@route.get("/getall/{uid}", response_model=list[Goal])
def get_goals(gse: gse, uid: int):
    return gse.get_goals(uid)

@route.get("/get/{goal_id}", response_model=Goal)
def get_goal(goal_id: int, gse: gse):
    return gse.get_goal(goal_id)

@route.put("/update", response_model=Goal)
def update_goal(goal: GoalUpdate, gse: gse):
    return gse.update_goal(goal)

@route.delete("/delete/{goal_id}")
def delete_goal(goal_id: int, gse: gse):
    return gse.delete_goal(goal_id)