from datetime import datetime, timedelta, timezone
from enum import StrEnum
import os
import jwt
from typing import Annotated
from dotenv import load_dotenv
from fastapi import Header
from Core.Service.Exceptions.Exceptions import UnauthorizedException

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


def _read_uid(authorization: str | None, expected: TokenType) -> int:
    """The user id from an Authorization header holding a valid token of the `expected` type."""
    if authorization is None:
        raise UnauthorizedException(
            message="Missing Authorization header",
        )
    token = authorization.split(" ")[1] if " " in authorization else authorization
    try:
        payload = jwt.decode(token, PUBLIC_KEY, algorithms=[ALGORITHM])
        if payload["type"] != expected:
            raise jwt.InvalidTokenError("Wrong token type")
        return int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException(
            message="Token has expired",
        )
    except (jwt.InvalidTokenError, KeyError, ValueError) as e:
        # Malformed, wrongly signed, the wrong type, or without a usable user id.
        raise UnauthorizedException(
            message="Invalid token",
        ) from e

def get_current_user(authorization: Annotated[str | None, Header()] = None) -> int:
    return _read_uid(authorization, TokenType.ACCESS)

def get_refresh_user(authorization: Annotated[str | None, Header()] = None) -> int:
    """For the one route that trades a refresh token for new tokens."""
    return _read_uid(authorization, TokenType.REFRESH)

def _create_token(uid: str, token_type: TokenType, lifetime: timedelta) -> str:
    payload = {"sub": uid, "type": token_type, "exp": datetime.now(timezone.utc) + lifetime}
    return jwt.encode(payload, PUBLIC_KEY, algorithm=ALGORITHM)

def create_access_token(uid: str) -> str:
    return _create_token(uid, TokenType.ACCESS, timedelta(hours=1))

def create_refresh_token(uid: str) -> str:
    return _create_token(uid, TokenType.REFRESH, timedelta(days=30))
