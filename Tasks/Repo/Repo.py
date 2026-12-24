from datetime import datetime

from psycopg import Connection
from psycopg.rows import class_row

from Tasks.Models import Task, TaskUpdate, TaskCreate


def get_task(conn: Connection, task_id: int, uid: int) -> Task | None:
    """A task, only if its goal belongs to `uid` (tasks have no uid of their own)."""
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            SELECT t.* FROM tasks t
            JOIN goals g ON g.id = t.gid
            WHERE t.id = %s AND g.uid = %s
            """,
            (task_id, uid),
        )
        return cursor.fetchone()
    
def get_todays_task(conn: Connection, uid: int, deadline: datetime) -> list[Task] | None:
    """A task, only if its goal belongs to `uid` (tasks have no uid of their own)."""
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            SELECT t.* FROM tasks t
            JOIN goals g ON g.id = t.gid
            WHERE g.uid = %s AND t.deadline = %s
            """,
            (uid, deadline),
        )
        return cursor.fetchall()
    
def create_task(conn: Connection, task: TaskCreate) -> Task | None:
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            INSERT INTO tasks (gid, title, description, status, deadline) VALUES (%(title)s, %(description)s, %(status)s, %(deadline)s)
            RETURNING *
            """,
            task.model_dump(),
        )
        return cursor.fetchone()

def update_task(conn: Connection, task: TaskUpdate) -> Task | None:
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute("UPDATE tasks SET title = COALESCE(%(title)s, title), description = COALESCE(%(description)s, description), status = COALESCE(%(status)s, status), deadline = COALESCE(%(deadline)s, deadline) WHERE id = %(id)s RETURNING *",
                       task.model_dump()
                       )
        cursor.fetchone()

def delete_task(conn: Connection, task_id: int) -> bool:
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM tasks WHERE id = %s", (task_id, ))
        return cursor.rowcount > 0
