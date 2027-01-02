from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from psycopg import Connection

from Core.Service.Exceptions.Exceptions import ConflictException, ValidationException, ValueNotFoundException
from Goals.Repo import Repo as goals_repo
from Logs.Models import DateMap, Log
from Logs.Service.Service import LogService
import Tasks.Repo.Repo as repo
from Tasks.Models import Task, TaskCreate, TaskUpdate


class TaskService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn
        self.logs = LogService(conn)

    def complete_task(self, task_id: int, uid: int, time_zone: str = "UTC") -> DateMap:
        with self.conn.transaction():
            root = repo.lock_task_root(self.conn, task_id, uid)
            if root is None or root.removed_at is not None:
                raise ValueNotFoundException(message="Task not found")
            if root.id == task_id and repo.has_open_subtasks(self.conn, task_id, uid):
                raise ConflictException("Finish its subtasks first", code="open_subtasks")
            task = repo.complete_task(self.conn, task_id, uid)
            if task is None or task.removed_at is None:
                raise ValueNotFoundException(message="Task not found")
            log = Log(
                uid=uid,
                gid=task.gid,
                tid=task.id,
                title=task.title,
                creation_time=task.created_at,
                completion_time=task.removed_at,  # the database's clock, like created_at
            )
            self.logs.add_log(log)
        return DateMap(date=log.completion_time.astimezone(ZoneInfo(time_zone)).date(), count=1)

    def undo_complete(self, task_id: int, uid: int) -> Task:
        with self.conn.transaction():
            root = repo.lock_task_root(self.conn, task_id, uid)
            if root is None or (root.id != task_id and root.removed_at is not None):
                raise ValueNotFoundException(message="Task can no longer be undone")
            res = repo.undo_complete(self.conn, task_id=task_id, uid=uid)
            if res is None:
                raise ValueNotFoundException(message="Task can no longer be undone")
            if root.id == task_id and root.removed_at is not None and not root.status:
                repo.restore_subtasks(self.conn, task_id, uid, root.removed_at)
            # Only completed tasks have a log; a deleted one has nothing to remove.
            self.logs.remove_log(task_id)
        return res

    def create_task(self, task: TaskCreate, uid: int) -> Task:
        if task.title.isspace():
            raise ValidationException("Title cannot be empty String")
        if task.deadline < datetime.now(timezone.utc):
            raise ValidationException("Deadline cannot be in the past")

        with self.conn.transaction():
            if task.parent_id is not None:
                root = repo.lock_task_root(self.conn, task.parent_id, uid)
                if root is None or root.gid != task.gid:
                    raise ValueNotFoundException("Parent task not found")
                if root.id != task.parent_id:
                    parent = repo.get_task(self.conn, task.parent_id, uid)
                    if parent is None:
                        raise ValueNotFoundException("Parent task not found")
                    raise ValidationException("A subtask cannot have subtasks")
                if root.removed_at is not None:
                    raise ValueNotFoundException("Parent task not found")
            res = repo.create_task(self.conn, task, uid)
            if res is None:
                raise ValueNotFoundException("Goal not found")
        return res

    def get_todays_tasks(self, uid: int, end: datetime) -> list[Task]:
        return repo.get_todays_task(self.conn, uid, end)
    
    def get_goal_tasks(self, uid: int, goal_id: int) -> list[Task]:
        # 404 if the goal doesn't exist or belongs to another user; a goal without tasks gives []
        if goals_repo.get_goal(self.conn, goal_id, uid) is None:
            raise ValueNotFoundException("Goal not found")
        return repo.get_goals_tasks(self.conn, uid, goal_id)
    
    def update_task(self, uid: int, task: TaskUpdate) -> Task:
        if task.title is not None and task.title.isspace():
            raise ValidationException("Title cannot be empty String")
        res = repo.update_task(self.conn, task, uid)
        if res is None:
            raise ValueNotFoundException("Task not found")
        return res
    
    def delete_task(self, uid: int, task_id: int) -> bool:
        with self.conn.transaction():
            root = repo.lock_task_root(self.conn, task_id, uid)
            if root is None or not repo.delete_task(self.conn, task_id=task_id, uid=uid):
                raise ValueNotFoundException("Task not found")
        return True
