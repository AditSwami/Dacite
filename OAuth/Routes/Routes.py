from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from Users.Models import UserAuth


route = APIRouter(prefix="/oauth", tags=["OAuth"])

templates = Jinja2Templates(directory="OAuth")  # from fastapi.templating

@route.get("/login")
def oauth_serve_login(request: Request, external_auth_id: str):
    return templates.TemplateResponse(request, "Auth_Screen.html", {"external_auth_id": external_auth_id})

@route.post("/credentials")
def check_user(creds: UserAuth):
    pass