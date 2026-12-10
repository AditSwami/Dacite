"""Repo-layer models: mirror the "tasks" and "task_logs" tables exactly."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TaskRecord(BaseModel):
    """A row read from "tasks"."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    gid: int
    name: str
    description: str | None
    status: bool
    deadline: datetime
    created_at: datetime


class TaskInsert(BaseModel):
    gid: int
    name: str
    description: str | None = None
    status: bool = False
    deadline: datetime


class TaskUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: bool | None = None
    deadline: datetime | None = None


class TaskLogRecord(BaseModel):
    """A row read from "task_logs"."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    tid: int
    creation_time: datetime
    completion_time: datetime


class TaskLogInsert(BaseModel):
    tid: int
    creation_time: datetime
    completion_time: datetime
