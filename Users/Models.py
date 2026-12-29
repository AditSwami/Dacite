"""All User models. Field names match the "users" table, so no conversion is needed."""
import base64
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

MAX_PHOTO_BYTES = 1_000_000
# Base64 turns every 3 bytes into 4 characters; checked first so huge input is never decoded.
MAX_PHOTO_CHARS = (MAX_PHOTO_BYTES + 2) // 3 * 4
JPEG_MAGIC = b"\xff\xd8\xff"  # every JPEG starts with these bytes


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

class UserStats(BaseModel):
    """Counts shown on the profile page."""
    goals_completed: int
    tasks_completed: int
    active_goals: int
    ongoing_tasks: int


class PhotoUpload(BaseModel):
    """Request body for setting the profile photo: sent as base64, held as the decoded JPEG."""
    photo: bytes

    @field_validator("photo", mode="before")
    @classmethod
    def _decode_jpeg(cls, value):
        if not isinstance(value, str):
            raise ValueError("photo must be a base64 string")
        if len(value) > MAX_PHOTO_CHARS:
            raise ValueError("photo is too large")
        try:
            # validate=True: otherwise characters outside the alphabet are silently skipped.
            data = base64.b64decode(value, validate=True)
        except ValueError:
            raise ValueError("photo is not valid base64") from None
        if len(data) > MAX_PHOTO_BYTES:
            raise ValueError("photo is too large")
        if not data.startswith(JPEG_MAGIC):
            raise ValueError("photo must be a JPEG")
        return data


class UserPhoto(BaseModel):
    """What the photo routes return; None means no photo."""
    photo: str | None
