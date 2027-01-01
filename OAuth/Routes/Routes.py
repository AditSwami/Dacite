from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request
from fastapi.templating import Jinja2Templates

from Core.Service.Security.Auth.Auth import Role, allow
import OAuth.Service.Service as service
from Core.Service.Service import get_service
from Users.Service.Service import UserService
from Core.Service.Exceptions.Exceptions import UnauthorizedException, ValidationException

route = APIRouter(prefix="/oauth", tags=["OAuth"])

templates = Jinja2Templates(directory="OAuth")  # from fastapi.templating
use = Annotated[UserService, Depends(get_service("user"))]

@route.get("/login", openapi_extra=allow(Role.MCP))
def oauth_serve_login(request: Request, external_auth_id: str):
    return templates.TemplateResponse(request, "Auth_Screen.html", {"external_auth_id": external_auth_id})

@route.post("/login", openapi_extra=allow(Role.MCP))
def check_user(request: Request, external_auth_id: Annotated[str, Form()], username: Annotated[str, Form()], password: Annotated[str, Form()], use: use):
    # inside check_user
    try:
        return service.check_user(external_auth_id=external_auth_id, username=username, password=password, use=use)
    except UnauthorizedException:
        return templates.TemplateResponse(
            request,
            "Auth_Screen.html",
            {"external_auth_id": external_auth_id, "username": username,
            "error": "Wrong username or password."},
            status_code=401,
        )
    except ValidationException as exc:
        if exc.code != "login_link_expired":
            raise
        return templates.TemplateResponse(
            request,
            "Auth_Screen.html",
            {"external_auth_id": external_auth_id, "username": username,
            "error": exc.message},
            status_code=exc.status_code,
        )
