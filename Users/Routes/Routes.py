from typing import Annotated

from fastapi import APIRouter, Depends

from Core.Service.Security.Auth.Auth import get_current_user, get_refresh_user
from Users.Models import PhotoUpload, UserAuth, UserCreate, UserLogin, UserPhoto, UserPublic, UserStats, UserUpdate
from Users.Service.Service import UserService
import Core.Service.Service as CoreService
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

service = CoreService.get_service(tag="user")


use = Annotated[UserService, Depends(service)]
curr_uid = Annotated[int, Depends(get_current_user)]
refresh_uid = Annotated[int, Depends(get_refresh_user)]

@public.post("/create", response_model=UserAuth)
def create_user(body: UserCreate, use: use):
    return use.create_user(body)

@public.post("/login", response_model=UserAuth)
def login(body: UserLogin, use: use):
    return use.get_user(username=body.username, password=body.password)

# Puts the password in the URL, and so in access logs. Remove once the app uses /users/login.
@public.get("/get/{username}/{password}", response_model=UserAuth, deprecated=True)
def get_user(username: str, password: str, use: use):
    return use.get_user(username=username, password=password)

@public.get("/get", response_model=UserAuth)
def get_user_refresh_token(use: use, uid: refresh_uid):
    return use.get_user_refresh_token(uid=uid)

@private.put("/update", response_model=UserPublic)
def update_user(body: UserUpdate, use: use, uid: curr_uid):
    return use.update_user(uid, body)

@private.get("/stats", response_model=UserStats)
def get_stats(use: use, uid: curr_uid):
    return use.get_stats(uid)

@private.get("/photo", response_model=UserPhoto)
def get_photo(use: use, uid: curr_uid):
    return use.get_photo(uid)

@private.put("/photo", response_model=UserPhoto)
def set_photo(body: PhotoUpload, use: use, uid: curr_uid):
    return use.set_photo(uid, body)

@private.delete("/photo", response_model=bool)
def delete_photo(use: use, uid: curr_uid):
    return use.delete_photo(uid)
