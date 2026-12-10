from datetime import datetime
from pydantic import BaseModel, ConfigDict


class User(BaseModel):
    username: str
    password: str

class UserRecord(User):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    password: str
    created_at: datetime

class UserUpdate(BaseModel):
    id: str
    username: str | None = None
    password: str | None = None
