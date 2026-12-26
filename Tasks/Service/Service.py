from psycopg import Connection

from Core.Service.Exceptions.Exceptions import ValueNotFoundException
from Logs.Models import Log
from Logs.Service.Service import LogService
import Tasks.Repo.Repo as repo
from Tasks.Models import TaskCreate
import Core.Service.Exceptions.Exceptions as ex
import datetime


class TaskService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn
        self.logs = LogService(conn)

    def complete_task(self, task_id: int, uid: int) -> Log:
        task = repo.get_task(self.conn, task_id, uid)
        if task is None:
            raise ValueNotFoundException(message="Task not found")

        log = Log(
            uid=uid,
            gid=task.gid,
            tid=task.id,
            creation_time=task.created_at,
            completion_time=datetime.datetime.now()
        )
        with self.conn.transaction():
            self.logs.add_log(log)
            repo.delete_task(self.conn, task.id)
        return log

    def create_task(self, task: TaskCreate):
        res = repo.create_task(self.conn, task)
        if res is None:
            raise ex.AppException("Failed to create task")
        
    def get_todays_tasks(self, uid: int):
        res = repo.get_todays_task(self.conn, uid, datetime.datetime.now())
        if res is None:
            raise ex.ValueMissingException("No tasks in goal")
        return res
