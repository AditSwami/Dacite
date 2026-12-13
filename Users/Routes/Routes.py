from typing import Annotated

from fastapi import APIRouter, Depends

from Core.Service.Auth.Auth import get_current_user
from Users.Models import UserCreate, UserPublic, UserUpdate
from Users.Service.Service import UserService
from Core.Database.Connections.GetConn import dbCon


route = APIRouter(
    prefix="/users", 
    tags=["Users"],
    dependencies=[Depends(get_current_user)],
    )

def get_user_service(conn: dbCon) -> UserService:
    return UserService(conn)


use = Annotated[UserService, Depends(get_user_service)]
curr_uid = Annotated[int, Depends(get_current_user)]

@route.post("/create", response_model=UserPublic)
def create_user(body: UserCreate, svn: use):
    return svn.create_user(body)

@route.get("/get", response_model=UserPublic)
def get_user(body: UserCreate, svn: use):
    return svn.get_user(body)

@route.put("/update", response_model=UserPublic)
def update_user(body: UserUpdate, svn: use, uid: curr_uid):
    return svn.update_user(uid, body)
