"""Service-layer models: Task and TaskLog as business logic sees them."""
from datetime import datetime

from pydantic import BaseModel, model_validator

from Tasks.Repo.Models import TaskLogRecord, TaskRecord


class Task(BaseModel):
    id: int
    goal_id: int
    name: str
    description: str | None
    completed: bool
    deadline: datetime
    created_at: datetime

    @classmethod
    def from_record(cls, record: TaskRecord) -> "Task":
        return cls(
            id=record.id,
            goal_id=record.gid,
            name=record.name,
            description=record.description,
            completed=record.status,
            deadline=record.deadline,
            created_at=record.created_at,
        )


class CreateTask(BaseModel):
    goal_id: int
    name: str
    description: str | None = None
    deadline: datetime


class UpdateTask(BaseModel):
    name: str | None = None
    description: str | None = None
    completed: bool | None = None
    deadline: datetime | None = None


class TaskLog(BaseModel):
    id: int
    task_id: int
    creation_time: datetime
    completion_time: datetime

    @model_validator(mode="after")
    def _completion_after_creation(self) -> "TaskLog":
        if self.completion_time < self.creation_time:
            raise ValueError("completion_time must not be before creation_time")
        return self

    @classmethod
    def from_record(cls, record: TaskLogRecord) -> "TaskLog":
        return cls(
            id=record.id,
            task_id=record.tid,
            creation_time=record.creation_time,
            completion_time=record.completion_time,
        )
