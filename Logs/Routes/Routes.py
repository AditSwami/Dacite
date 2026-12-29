from typing import Annotated

from fastapi import APIRouter, Depends, Query

from Core.Service.Security.Auth.Auth import get_current_user
import Core.Service.Service as CoreService
from Logs.Models import HeatMap, PublicHeatMap, PublicGoalMap, GoalMap, PublicReview, ReviewRange
from Logs.Service.Service import LogService


route = APIRouter(
    prefix="/logs",
    tags=["Logs"],
    dependencies=[Depends(get_current_user)],
    )

service = CoreService.get_service(tag="log")

lse = Annotated[LogService, Depends(service)]
curr_uid = Annotated[int, Depends(get_current_user)]


@route.get("/heatmap", response_model=PublicHeatMap)
def get_heatmap(
    heatmap: Annotated[HeatMap, Query()],
    lse: lse,
    uid: curr_uid,
):
    return lse.get_month_heatmap(heatmap, uid)

@route.get("/goalmap", response_model=PublicGoalMap)
def get_goalmap(
    goalmap: Annotated[GoalMap, Query()],
    lse: lse,
    uid: curr_uid,
):
    return lse.get_goal_heatmap(goalmap, uid)

@route.get("/review", response_model=PublicReview)
def get_review(
    review: Annotated[ReviewRange, Query()],
    lse: lse,
    uid: curr_uid,
):
    return lse.get_review(review, uid)
