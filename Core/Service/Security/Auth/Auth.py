from datetime import datetime, timedelta, timezone
from enum import StrEnum
import os
from pathlib import Path
import jwt
from typing import Annotated
from dotenv import load_dotenv
from fastapi import Header, Request
from Core.Service.Exceptions.Exceptions import UnauthorizedException, RestrictedActionException

load_dotenv(".env.development")  # Load environment variables from .env file

ALGORITHM = os.getenv("ALGORITHM", "HS256")
PUBLIC_KEY = os.getenv("PUBLIC_KEY", "")
if not PUBLIC_KEY:
    # Tokens signed with an empty key can be forged by anyone.
    raise RuntimeError("PUBLIC_KEY is not set. Add a long random signing key to .env.development or the environment.")


class TokenType(StrEnum):
    """The `type` claim, so one kind of token can't be used as the other."""
    ACCESS = "access"
    REFRESH = "refresh"
    
class Role(StrEnum):
    USER = "user"
    MCP = "mcp"


def allow(*roles: Role) -> dict:
    """Who may call a route: `openapi_extra=allow(...)`. A route without it is for users only."""
    return {"X-roles": list(roles)}


# Role (the `aud` claim) -> (key that verifies it, algorithm). Each role has its own key,
# so a token can't claim another role. Without the MCP key file, MCP tokens are refused.
KEYS = {Role.USER: (PUBLIC_KEY, ALGORITHM)}

MCP_PUBLIC_KEY_FILE = Path(os.getenv("MCP_PUBLIC_KEY_FILE", Path(__file__).resolve().parents[4] / "mcp_public.pem"))
if MCP_PUBLIC_KEY_FILE.is_file():
    KEYS[Role.MCP] = (MCP_PUBLIC_KEY_FILE.read_text(), "RS256")


def _read_uid(authorization: str | None, expected: TokenType) -> tuple[int, str]:
    """The user id from an Authorization header holding a valid token of the `expected` type."""
    if authorization is None:
        raise UnauthorizedException(
            message="Missing Authorization header",
        )
    token = authorization.split(" ")[1] if " " in authorization else authorization
    
    try:
        # Read without checking, only to pick the key. The second decode proves the claim.
        role = Role(jwt.decode(token, options={"verify_signature": False})["aud"])
        key, algorithm = KEYS[role]
        payload = jwt.decode(
            token, key, algorithms=[algorithm], audience=role,
            options={"require": ["sub", "exp", "aud", "type"]},
        )
        if payload["type"] != expected:
            raise jwt.InvalidTokenError("Wrong token type")
        return (int(payload["sub"]), role)
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException(
            message="Token has expired",
        )
    except (jwt.InvalidTokenError, KeyError, ValueError) as e:
        # Malformed, wrongly signed, the wrong type, or without a usable user id.
        raise UnauthorizedException(
            message="Invalid token",
        ) from e

def get_current_user(request: Request, authorization: Annotated[str | None, Header()] = None) -> int:
    caller = _read_uid(authorization=authorization, expected=TokenType.ACCESS)
    
    route = request.scope["route"]
    extra = route.openapi_extra or {}
    allowed = extra.get("X-roles", [Role.USER])
    
    if caller[1] not in allowed:
        raise RestrictedActionException()
    
    return caller[0]
 

def get_refresh_user(request: Request, authorization: Annotated[str | None, Header()] = None) -> int:
    caller = _read_uid(authorization=authorization, expected=TokenType.REFRESH)
    
    route = request.scope["route"]
    extra = route.openapi_extra or {}
    allowed = extra.get("X-roles", [Role.USER])
    
    if caller[1] not in allowed:
        raise RestrictedActionException()
    
    return caller[0]

def _create_token(uid: str, token_type: TokenType, lifetime: timedelta, aud: str) -> str:
    payload = {"sub": uid, "type": token_type, "exp": datetime.now(timezone.utc) + lifetime, "aud": aud}
    return jwt.encode(payload, PUBLIC_KEY, algorithm=ALGORITHM)

def create_access_token(uid: str) -> str:
    return _create_token(uid, TokenType.ACCESS, timedelta(hours=1), aud="user")

def create_refresh_token(uid: str) -> str:
    return _create_token(uid, TokenType.REFRESH, timedelta(days=30), aud="user")
