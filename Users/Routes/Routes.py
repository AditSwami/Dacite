from typing import Annotated

from fastapi import APIRouter, Depends

from Core.Service.Auth.Auth import encode_uid, get_current_user
from Users.Models import UserAuth, UserCreate, UserPublic, UserUpdate
from Users.Service.Service import UserService
from Core.Database.Connections.GetConn import dbCon


public = APIRouter(
    prefix="/users", 
    tags=["Users"],
    )
private = APIRouter(
    prefix="/users", 
    tags=["Users"],
    dependencies=[Depends(get_current_user)],
    )

def get_user_service(conn: dbCon) -> UserService:
    return UserService(conn)

use = Annotated[UserService, Depends(get_user_service)]
curr_uid = Annotated[int, Depends(get_current_user)]

@public.post("/create", response_model=UserAuth)
def create_user(body: UserCreate, svn: use):
    return svn.create_user(body)

@public.get("/get", response_model=UserAuth)
def get_user(body: UserCreate, svn: use):
    return svn.get_user(body)

@private.put("/update", response_model=UserPublic)
def update_user(body: UserUpdate, svn: use, uid: curr_uid):
    return svn.update_user(uid, body)
