"""All Goal models. Field names match the "goals" table, so no conversion is needed."""
from datetime import datetime
from enum import StrEnum

from pydantic import AwareDatetime, BaseModel, Field


class GoalStatus(StrEnum):
    """Allowed values of goals.status (the DB enforces the same list with a CHECK)."""
    QUEUED = "queued"
    ACTIVE = "active"
    CLOSED = "closed"


class GoalBase(BaseModel):
    """Fields shared by every Goal model."""
    title: str = Field(min_length=5, max_length=50)  # goals.title is VARCHAR(50)
    description: str | None = Field(default=None, min_length=10)
    deadline: AwareDatetime  # must include a timezone
    status: GoalStatus = GoalStatus.QUEUED  # optional on create; new goals start queued


class GoalCreate(GoalBase):
    """Request body for creating a goal."""
    uid: int

class GoalUpdate(BaseModel):
    """Request body for a partial update; None means leave unchanged."""
    id: int
    title: str | None = Field(default=None, min_length=5, max_length=50)
    description: str | None = Field(default=None, min_length=10)
    deadline: AwareDatetime | None = None
    status: GoalStatus | None = None
    updated_at: datetime | None = None


class Goal(GoalBase):
    """A full row from "goals". Safe to return from the API as-is."""
    id: int
    uid: int
    created_at: datetime
    updated_at: datetime
    completed_tasks: int  # counted from task_logs, since finished tasks are purged from "tasks"
    
class GoalPublic(GoalBase):
    """Goal information that can be sent to client"""
    id: int
    created_at: datetime
    updated_at: datetime
    completed_tasks: int  # counted from task_logs, since finished tasks are purged from "tasks"
