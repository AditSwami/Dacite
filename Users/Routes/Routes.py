from typing import Annotated

from fastapi import APIRouter, Depends

from Users.Models import UserCreate, UserUpdate
from Users.Service.Service import UserService
from Core.Database.Connections.GetConn import dbCon


route = APIRouter(prefix="/users", tags=["Users"])

def get_user_service(conn: dbCon) -> UserService:
    return UserService(conn)

use = Annotated[UserService, Depends(get_user_service)]



@route.post("/create")
def create_user(user: UserCreate, svn: use):
    return svn.create_user(user)

@route.get("/get")
def get_user(user: UserCreate, svn: use):
    return svn.get_user(user)

@route.put("/update")
def update_user(user: UserUpdate, svn: use):
    return svn.update_user(user)