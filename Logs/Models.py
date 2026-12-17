from pydantic import BaseModel
import datetime

class DateMap(BaseModel):
    date: datetime.datetime
    count: int = 0
    
class HeatMap(BaseModel):
    uid: int
    start_date: datetime.datetime
    end_date: datetime.datetime
    
class PublicHeatMap(BaseModel):
    start_date: datetime.datetime
    end_date: datetime.datetime
    heatmap: list[DateMap]

class GoalMap(HeatMap):
    gid: str
    
class PublicGoalMap(PublicHeatMap):
    gid: str