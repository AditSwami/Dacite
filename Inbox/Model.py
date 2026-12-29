import datetime

from pydantic import AwareDatetime, BaseModel, Field

class MessageBase(BaseModel):
    """Fields shared by every Message model."""
    title: str
    description: str
    deadline: AwareDatetime  # must include a timezone
    
class MessageCreate(MessageBase):
    """Request body for creating a message. uid comes from the auth token, not the body."""
    # Accepting a message makes it a task, so titles follow the same limits as tasks.
    title: str = Field(min_length=1, max_length=50)
    gid: int
    
class MessagePublic(MessageBase):
    """Message information that can be sent to client"""
    id: int
    gid: int
    created_at: datetime.datetime
    read: datetime.datetime | None = None  # when it was read; None means unread
    
class MessageUpdate(BaseModel):
    """Request body for a partial update; None means leave unchanged. id comes from the path."""
    id: int
    title: str | None = Field(default=None, min_length=1, max_length=50)
    description: str | None = None
    deadline: AwareDatetime | None = None
    read: AwareDatetime | None = None  # when the message was read
