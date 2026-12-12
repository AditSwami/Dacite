from typing import Annotated

from fastapi import APIRouter, Body, Depends
from pydantic import ValidationError

from Users.Models import UserCreate, UserUpdate
from Users.Service.Service import UserService
from Core.Database.Connections.GetConn import dbCon
from Core.Service.Exceptions.Exceptions import ValidationException, format_errors


route = APIRouter(prefix="/users", tags=["Users"])

def get_user_service(conn: dbCon) -> UserService:
    return UserService(conn)

use = Annotated[UserService, Depends(get_user_service)]

# Raw JSON object; each route validates it itself so the length limits
# in UserCreate/UserUpdate raise our ValidationException.
RawBody = Annotated[dict, Body()]


@route.post("/create")
def create_user(body: RawBody, svn: use):
    try:
        user = UserCreate.model_validate(body)
    except ValidationError as e:
        raise ValidationException(
            message="Invalid user data",
            code="validation_error",
            status_code=422,
            details=format_errors(e.errors()),
        ) from e
    return svn.create_user(user)

@route.get("/get")
def get_user(body: RawBody, svn: use):
    try:
        user = UserCreate.model_validate(body)
    except ValidationError as e:
        raise ValidationException(
            message="Invalid user data",
            code="validation_error",
            status_code=422,
            details=format_errors(e.errors()),
        ) from e
    return svn.get_user(user)

@route.put("/update")
def update_user(body: RawBody, svn: use):
    try:
        user = UserUpdate.model_validate(body)
    except ValidationError as e:
        raise ValidationException(
            message="Invalid user data",
            code="validation_error",
            status_code=422,
            details=format_errors(e.errors()),
        ) from e
    return svn.update_user(user)
