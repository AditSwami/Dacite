from psycopg import Connection

from Core.Service.Exceptions.Exceptions import ValueNotFoundException
from Logs.Models import Log
from Logs.Service.Service import LogService
import Tasks.Repo.Repo as repo


class TaskService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn
        self.logs = LogService(conn)

    def complete_task(self, task_id: int, uid: int) -> Log:
        """Log the task as completed, then delete it.

        Both happen in one transaction: a task is never removed without
        its log, and never logged twice.
        """
        task = repo.get_task(self.conn, task_id, uid)
        if task is None:
            raise ValueNotFoundException(message="Task not found")

        log = Log(
            uid=uid,
            gid=task.gid,
            tid=task.id,
            creation_time=task.created_at,
            completion_time=repo.db_now(self.conn),
        )
        with self.conn.transaction():
            self.logs.add_log(log)
            repo.delete_task(self.conn, task.id)
        return log
