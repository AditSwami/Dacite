"""Routes-layer models: request bodies and responses for the users API."""
from datetime import datetime

from pydantic import BaseModel, Field

from Users.Service.Models import User


class UserCreateRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8)


class UserUpdateRequest(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=50)
    password: str | None = Field(default=None, min_length=8)


class UserResponse(BaseModel):
    """Never includes the password."""

    id: int
    username: str
    created_at: datetime

    @classmethod
    def from_domain(cls, user: User) -> "UserResponse":
        return cls(id=user.id, username=user.username, created_at=user.created_at)
