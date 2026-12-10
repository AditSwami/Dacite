"""Service-layer models: the Goal as business logic sees it."""
from datetime import datetime

from pydantic import BaseModel

from Goals.Repo.Models import GoalRecord


class Goal(BaseModel):
    id: int
    user_id: int
    description: str
    deadline: datetime
    created_at: datetime

    @classmethod
    def from_record(cls, record: GoalRecord) -> "Goal":
        return cls(
            id=record.id,
            user_id=record.uid,
            description=record.description,
            deadline=record.deadline,
            created_at=record.created_at,
        )


class CreateGoal(BaseModel):
    user_id: int
    description: str
    deadline: datetime


class UpdateGoal(BaseModel):
    description: str | None = None
    deadline: datetime | None = None
