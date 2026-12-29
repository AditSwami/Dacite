from datetime import datetime, timedelta, timezone
import os
import jwt
from typing import Annotated
from dotenv import load_dotenv
from fastapi import Header
from Core.Service.Exceptions.Exceptions import UnauthorizedException

load_dotenv(".env.development")  # Load environment variables from .env file

ALGORITHM = os.getenv("ALGORITHM", "HS256")
PUBLIC_KEY = os.getenv("PUBLIC_KEY", "")


def get_current_user(authorization: Annotated[str | None, Header()] = None) -> int:
    if authorization is None:
        raise UnauthorizedException(
            message="Missing Authorization header",
        )
    token = authorization.split(" ")[1] if " " in authorization else authorization
    try:
        uid = jwt.decode(token, PUBLIC_KEY, algorithms=[ALGORITHM])["sub"]
        return int(uid)
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException(
            message="Token has expired",
        )
    except (jwt.InvalidTokenError, KeyError, ValueError) as e:
        # Malformed, wrongly signed, or without a usable user id.
        raise UnauthorizedException(
            message="Invalid token",
        ) from e
    
def encode_uid(uid: str) -> str:
    payload = {"sub": uid, "exp": datetime.now(timezone.utc) + timedelta(hours=1)}
    return jwt.encode(payload, PUBLIC_KEY, algorithm=ALGORITHM)

def refresh_code(uid: str):
    payload = {"sub": uid, "exp": datetime.now(timezone.utc) + timedelta(days=30)}
    return jwt.encode(payload, PUBLIC_KEY, algorithm=ALGORITHM)