"""Repo-layer models: mirror the "goals" table exactly."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class GoalRecord(BaseModel):
    """A row read from "goals"."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    uid: int
    description: str
    deadline: datetime
    created_at: datetime


class GoalInsert(BaseModel):
    uid: int
    description: str
    deadline: datetime


class GoalUpdate(BaseModel):
    description: str | None = None
    deadline: datetime | None = None
