"""All User models. Field names match the "users" table, so no conversion is needed."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    """Fields shared by every User model."""
    username: str = Field(min_length=3, max_length=50)


class UserCreate(UserBase):
    """Request body for creating a user (id and created_at come from the DB)."""
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    """Request body for signing in. No minimum lengths, so any wrong password is a plain 401."""
    username: str
    password: str = Field(max_length=128)


class UserUpdate(BaseModel):
    """Request body for a partial update; None means leave unchanged."""
    username: str | None = Field(default=None, min_length=3, max_length=50)
    password: str | None = Field(default=None, min_length=8, max_length=128)


class User(UserBase):
    """A full row from "users". Used inside the app; never returned by the API."""
    id: int
    password: str
    created_at: datetime
    updated_at: datetime


class UserPublic(UserBase):
    """What the API returns: everything except the password."""
    created_at: datetime
    updated_at: datetime
    
class UserAuth(UserPublic):
    """What the API returns: everything except the password."""
    access_token: str
    refresh_token: Optional[str]
    token_type: str = "bearer"