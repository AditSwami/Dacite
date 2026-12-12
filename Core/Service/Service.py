from argon2 import PasswordHasher
from psycopg import Connection

from Core.Service.Exceptions.Exceptions import AppException

ph = PasswordHasher()

def health_check(conn: Connection):
    try:
        conn.execute("SELECT 1")
        return {"status": "ok"}
    except Exception as e:
        raise AppException(
            message="Database connection failed",
            code="database_unavailable",
            status_code=503,
        ) from e