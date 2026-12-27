import datetime

from pydantic import BaseModel

class InboxBase(BaseModel):
    title: str
    description: str
    deadline: datetime.datetime
    
class InboxCreate(InboxBase):
    uid: int
    gid: int
    
class InboxPublic(InboxBase):
    id: int
    gid: int
    created_at: datetime.datetime
    
class InboxUpdate(BaseModel):
    id: int | None = None