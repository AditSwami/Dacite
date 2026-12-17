import datetime
from typing import Annotated

from fastapi import APIRouter, Depends

from Core.Service.Security.Auth.Auth import get_current_user
import Core.Service.Service as CoreService
from Logs.Models import HeatMap, PublicHeatMap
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
    start_date: datetime.datetime,
    end_date: datetime.datetime,
    lse: lse,
    uid: curr_uid,
):
    return lse.get_month_heatmap(
        HeatMap(uid=uid, start_date=start_date, end_date=end_date)
    )
