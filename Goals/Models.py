"""All Goal models. Field names match the "goals" table, so no conversion is needed."""
from datetime import datetime

from pydantic import BaseModel, Field


class GoalBase(BaseModel):
    """Fields shared by every Goal model."""
    title: str = Field(min_length=5)
    description: str = Field(min_length=10)
    deadline: datetime


class GoalCreate(GoalBase):
    """Request body for creating a goal."""
    uid: int

class GoalUpdate(BaseModel):
    """Request body for a partial update; None means leave unchanged."""
    id: int
    title: str | None = Field(default=None, min_length=5)
    description: str | None = Field(default=None, min_length=10)
    deadline: datetime | None = None
    updated_at: datetime | None = None


class Goal(GoalBase):
    """A full row from "goals". Safe to return from the API as-is."""
    id: int
    uid: int
    created_at: datetime
    updated_at: datetime
    
class GoalPublic(GoalBase):
    """Goal information that can be sent to client"""
    id: int
    created_at: datetime
    updated_at: datetime
