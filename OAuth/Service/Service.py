import os
from fastapi.responses import RedirectResponse
import httpx
from dotenv import load_dotenv
from Core.Service.Exceptions.Exceptions import ValidationException
from Users.Models import UserLogin
from Users.Service.Service import UserService

load_dotenv()

WORKOS_API_KEY = os.getenv("WORKOS_API_KEY", "")
WORKOS_CLIENT_ID = os.getenv("WORKOS_CLIENT_ID", "")

def check_user(external_auth_id: str, username: str, password: str, use: UserService):
    u_obj = UserLogin(username=username, password=password)
    user = use.get_user_mcp(user=u_obj)
    
    header ={
        "Authorization": f"Bearer {WORKOS_API_KEY}"
    }
    
    res = httpx.post(
        "https://api.workos.com/authkit/oauth2/complete",
        headers=header,
        json={
            "external_auth_id": external_auth_id,
            "user": {"id": str(user.id), "email": f"user-{user.id}@example.com"}
        },
        timeout=10
        )
    # WorkOS does not document the status for an invalid external_auth_id.
    # Only treat a missing authorization request as an unusable link.
    if res.status_code == httpx.codes.NOT_FOUND:
        raise ValidationException(
            "This sign-in link has expired or was already used. Go back to your app and connect again.",
            code="login_link_expired",
            status_code=400,
        )
    res.raise_for_status()
    return RedirectResponse(res.json()["redirect_uri"], status_code=303)
    