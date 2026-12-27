from collections.abc import Callable
from typing import Any

from psycopg import Connection

from Core.Service.Exceptions.Exceptions import AppException
from Core.Database.Connections.GetConn import dbCon
from Goals.Service.Service import GoalsService
from Inbox.Service.Service import InboxService
from Logs.Service.Service import LogService
from Tasks.Service.Service import TaskService
from Users.Service.Service import UserService
import Core.Repo.Repo as repo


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


def get_log_service(conn: dbCon) -> LogService:
    return LogService(conn)


def get_user_service(conn: dbCon) -> UserService:
    return UserService(conn)


def get_goal_service(conn: dbCon) -> GoalsService:
    return GoalsService(conn)


def get_task_service(conn: dbCon) -> TaskService:
    return TaskService(conn)

def get_inbox_service(conn: dbCon) -> InboxService:
    return InboxService(conn)


def get_service(tag: str) -> Callable[..., Any]:
    """Return the FastAPI dependency that builds the service for `tag`.

    Use it as `Depends(get_service("user"))`.
    """
    match tag:
        case "user":
            return get_user_service
        case "goal":
            return get_goal_service
        case "task":
            return get_task_service
        case "log":
            return get_log_service
        case "inbox":
            return get_inbox_service
        case _:
            raise ValueError(f"unknown service: {tag}")
        
    
def purge_old_tasks(conn: Connection) -> None:
    """Run one purge. app.py's purge_loop calls this every minute."""
    repo.purge_tasks_db(conn=conn)
