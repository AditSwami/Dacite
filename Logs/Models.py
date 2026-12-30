from pydantic import AwareDatetime, BaseModel
import datetime

from Core.Service.TimeZone import UserTimeZone

class DateMap(BaseModel):
    date: datetime.date
    count: int = 0
    
class HeatMap(BaseModel):
    start_date: datetime.datetime
    end_date: datetime.datetime
    timezone: UserTimeZone = "UTC"  # the zone whose days are counted
    
class PublicMap(BaseModel):
    """Fields shared by both map replies."""
    start_date: datetime.datetime
    end_date: datetime.datetime
    heatmap: list[DateMap]

class PublicHeatMap(PublicMap):
    total: int  # every task ever completed, not only in this range

class GoalMap(HeatMap):
    gid: int

class PublicGoalMap(PublicMap):
    gid: int
    
class Log(BaseModel):
    uid: int
    gid: int
    tid: int
    title: str | None = None
    completion_time: datetime.datetime
    creation_time: datetime.datetime
    
class ReviewRange(BaseModel):
    """Week boundaries chosen by the phone. previous is [previous_start, start), current is [start, end)."""
    previous_start: AwareDatetime
    start: AwareDatetime
    end: AwareDatetime

class CompletedTask(BaseModel):
    tid: int
    title: str | None
    completion_time: datetime.datetime

class GoalReview(BaseModel):
    gid: int
    title: str | None  # None once the goal is deleted
    count: int
    previous_count: int
    tasks: list[CompletedTask]  # current period only, newest first

class PublicReview(ReviewRange):
    total: int
    previous_total: int
    goals: list[GoalReview]
