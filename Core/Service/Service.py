from psycopg import Connection

from Core.Service.Exceptions.Exceptions import AppException


def health_check(conn: Connection):
    try:
        conn.execute("SELECT 1")
        return {"status": "ok"}
    except Exception as e:
        raise AppException(message="Database connection failed")