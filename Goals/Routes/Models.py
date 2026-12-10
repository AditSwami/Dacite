"""Routes-layer models: request bodies and responses for the goals API."""
from datetime import datetime

from pydantic import BaseModel, Field

from Goals.Service.Models import Goal


class GoalCreateRequest(BaseModel):
    user_id: int
    description: str = Field(min_length=1)
    deadline: datetime


class GoalUpdateRequest(BaseModel):
    description: str | None = Field(default=None, min_length=1)
    deadline: datetime | None = None


class GoalResponse(BaseModel):
    id: int
    user_id: int
    description: str
    deadline: datetime
    created_at: datetime

    @classmethod
    def from_domain(cls, goal: Goal) -> "GoalResponse":
        return cls(**goal.model_dump())
