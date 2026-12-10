"""Service-layer models: the User as business logic sees it."""
from datetime import datetime
from pydantic import BaseModel
from Users.Repo.Models import UserRecord


class User(BaseModel):
    id: int
    username: str
    password: str
    created_at: datetime

    @classmethod
    def from_record(cls, record: UserRecord) -> "User":
        return cls(**record.model_dump())


class CreateUser(BaseModel):
    username: str
    password: str


class UpdateUser(BaseModel):
    username: str | None = None
    password: str | None = None
