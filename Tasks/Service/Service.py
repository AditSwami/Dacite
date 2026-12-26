from psycopg import Connection

from Core.Service.Exceptions.Exceptions import ValueNotFoundException
from Logs.Models import Log
from Logs.Service.Service import LogService
import Tasks.Repo.Repo as repo
from Tasks.Models import Task, TaskCreate, TaskUpdate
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
            repo.delete_task(self.conn, task.id, uid)
        return log

    def create_task(self, task: TaskCreate, uid: int) -> Task:
        res = repo.create_task(self.conn, task, uid)
        if res is None:
            raise ex.AppException("Unable to create task")
        return res
        
    def get_todays_tasks(self, uid: int) -> list[Task]:
        res = repo.get_todays_task(self.conn, uid, datetime.datetime.now())
        if res is None:
            raise ex.ValueMissingException("No tasks in goal")
        return res
    
    def get_goal_tasks(self, uid: int, goal_id: int):
        res = repo.get_goals_tasks(self.conn, uid, goal_id)
        if res is None:
            raise ex.AppException("Unable to get tasks")
    
    def update_task(self, uid: int, task: TaskUpdate) -> Task:
        res = repo.update_task(self.conn, task, uid)
        if res is None:
            raise ex.AppException(message="Unable to update task")
        return res
    
    def delete_task(self, uid: int, task_id: int) -> bool:
        res = repo.delete_task(self.conn, task_id=task_id, uid=uid)
        if not res:
            raise ex.AppException(message="Unable to delete task")
        return res
