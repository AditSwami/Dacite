from datetime import datetime

from psycopg import Connection
from psycopg.rows import class_row, scalar_row

from Tasks.Models import Task, TaskUpdate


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
    
def update_task(conn: Connection, task: TaskUpdate):
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute("UPDATE tasks WHERE id = %(id)s SET title = COALESCE(%(title)s, title), description = COALESCE(%(description)s, description), status = COALESCE(%(status)s, status), deadline = COALESCE(%(deadline)s, deadline)",
                       task.model_dump()
                       )


def delete_task(conn: Connection, task_id: int) -> None:
    conn.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
