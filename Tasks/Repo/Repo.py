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
    
def get_goals_tasks(conn: Connection, uid: int, goal_id: int) -> list[Task] | None:
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            SELECT * FROM tasks t
            JOIN goals g ON g.id = t.gid
            WHERE g.id = %(goal_id)s AND g.uid = %(uid)s
            """,
            {"goal_id": goal_id, "uid": uid}
        )
        return cursor.fetchall()
    
def create_task(conn: Connection, task: TaskCreate, uid: int) -> Task | None:
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            INSERT INTO tasks (gid, title, description, status, deadline) 
            VALUES (%(gid)s, %(title)s, %(description)s, %(status)s, %(deadline)s)
            JOIN goals g ON g.id = t.gid
            WHERE g.uid = %(uid)s
            RETURNING *
            """,
            {**task.model_dump(), "uid": uid},
        )
        return cursor.fetchone()

def update_task(conn: Connection, task: TaskUpdate, uid: int) -> Task | None:
    """Update a task, only if its goal belongs to `uid`. None fields are left unchanged."""
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            UPDATE tasks t
            SET title = COALESCE(%(title)s, t.title),
                description = COALESCE(%(description)s, t.description),
                status = COALESCE(%(status)s, t.status),
                deadline = COALESCE(%(deadline)s, t.deadline),
                updated_at = CURRENT_TIMESTAMP
            JOIN goals g ON g.id = t.gid
            WHERE t.id = %(id)s AND g.uid = %(uid)s
            RETURNING t.*
            """,
            {**task.model_dump(), "uid": uid},
        )
        return cursor.fetchone()

def delete_task(conn: Connection, task_id: int, uid: int) -> bool:
    with conn.cursor() as cursor:
        cursor.execute(
            """
            DELETE FROM tasks t
            JOIN goals g ON g.id = t.gid 
            WHERE t.id = %(task)s AND g.uid = %(uid)s
            """, 
            {"task": task_id, "uid": uid}
        )
        return cursor.rowcount > 0
