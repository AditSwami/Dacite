"""All Goal models. Field names match the "goals" table, so no conversion is needed."""
from datetime import datetime

from pydantic import BaseModel, Field


class GoalBase(BaseModel):
    """Fields shared by every Goal model."""

    description: str = Field(min_length=1)
    deadline: datetime


class GoalCreate(GoalBase):
    """Request body for creating a goal."""

    uid: int


class GoalUpdate(BaseModel):
    """Request body for a partial update; None means leave unchanged."""

    description: str | None = Field(default=None, min_length=1)
    deadline: datetime | None = None


class Goal(GoalBase):
    """A full row from "goals". Safe to return from the API as-is."""

    id: int
    uid: int
    created_at: datetime
