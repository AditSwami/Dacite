"""Routes-layer models: request bodies and responses for the tasks API."""
from datetime import datetime

from pydantic import BaseModel, Field

from Tasks.Service.Models import Task, TaskLog


class TaskCreateRequest(BaseModel):
    goal_id: int
    name: str = Field(min_length=1, max_length=50)  # tasks.name is VARCHAR(50)
    description: str | None = None
    deadline: datetime


class TaskUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=50)
    description: str | None = None
    completed: bool | None = None
    deadline: datetime | None = None


class TaskResponse(BaseModel):
    id: int
    goal_id: int
    name: str
    description: str | None
    completed: bool
    deadline: datetime
    created_at: datetime

    @classmethod
    def from_domain(cls, task: Task) -> "TaskResponse":
        return cls(**task.model_dump())


class TaskLogResponse(BaseModel):
    id: int
    task_id: int
    creation_time: datetime
    completion_time: datetime

    @classmethod
    def from_domain(cls, log: TaskLog) -> "TaskLogResponse":
        return cls(**log.model_dump())
