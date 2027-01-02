"""All Task and TaskLog models. Field names match the tables, so no conversion is needed."""
from datetime import datetime

from pydantic import AwareDatetime, BaseModel, Field, model_validator


class TaskBase(BaseModel):
    """Fields shared by every Task model."""

    title: str = Field(min_length=1, max_length=50)  # tasks.title is VARCHAR(50)
    description: str | None = None
    deadline: AwareDatetime  # must include a timezone


class TaskCreate(TaskBase):
    """Request body for creating a task. status starts as False in the DB."""

    gid: int
    parent_id: int | None = None


class TaskUpdate(BaseModel):
    """Request body for a partial update; None means leave unchanged."""
    id: int
    title: str | None = Field(default=None, min_length=1, max_length=50)
    description: str | None = None
    deadline: AwareDatetime | None = None


class Task(TaskBase):
    """A full row from "tasks". Safe to return from the API as-is."""

    id: int
    gid: int
    parent_id: int | None
    status: bool  # True once completed
    created_at: datetime
    updated_at: datetime
    removed_at: datetime | None = None  # set when completed or deleted; purged 5 minutes later


class TaskLogCreate(BaseModel):
    """Input for recording a task log. gid is stored too, because the task
    row is deleted once completed and can't be joined to afterwards."""

    gid: int
    tid: int
    creation_time: datetime
    completion_time: datetime

    @model_validator(mode="after")
    def _completion_after_creation(self):
        if self.completion_time < self.creation_time:
            raise ValueError("completion_time must not be before creation_time")
        return self


class TaskLog(TaskLogCreate):
    """A full row from "task_logs"."""

    id: int