from pydantic import BaseModel
import datetime

class DateMap(BaseModel):
    date: datetime.date
    count: int = 0
    
class HeatMap(BaseModel):
    start_date: datetime.datetime
    end_date: datetime.datetime
    
class PublicHeatMap(BaseModel):
    start_date: datetime.datetime
    end_date: datetime.datetime
    heatmap: list[DateMap]

class GoalMap(HeatMap):
    gid: int

class PublicGoalMap(PublicHeatMap):
    gid: int
    
class Log(BaseModel):
    uid: int
    gid: int
    tid: int
    completion_time: datetime.datetime
    creation_time: datetime.datetime