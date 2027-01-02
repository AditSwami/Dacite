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
            WHERE t.id = %s AND g.uid = %s AND t.removed_at IS NULL
            """,
            (task_id, uid),
        )
        return cursor.fetchone()
    
def get_todays_task(conn: Connection, uid: int, end: datetime) -> list[Task]:
    """The user's tasks due from `start` up to, but not including, `end`: their day in their own time zone."""
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            SELECT t.* FROM tasks t
            JOIN goals g ON g.id = t.gid
            WHERE g.uid = %s
              AND t.deadline < %s
            ORDER BY t.deadline, t.id
            """,
            (uid, end),
        )
        return cursor.fetchall()
    
def get_goals_tasks(conn: Connection, uid: int, goal_id: int) -> list[Task]:
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            SELECT t.* FROM tasks t
            JOIN goals g ON g.id = t.gid
            WHERE g.id = %(goal_id)s AND g.uid = %(uid)s
            ORDER BY t.deadline, t.id
            """,
            {"goal_id": goal_id, "uid": uid}
        )
        return cursor.fetchall()
    
def create_task(conn: Connection, task: TaskCreate, uid: int) -> Task | None:
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            INSERT INTO tasks (gid, parent_id, title, description, deadline)
            SELECT g.id, %(parent_id)s, %(title)s, %(description)s, %(deadline)s
            FROM goals g
            WHERE g.uid = %(uid)s AND g.id = %(gid)s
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
                deadline = COALESCE(%(deadline)s, t.deadline),
                updated_at = CURRENT_TIMESTAMP
            FROM goals g
            WHERE t.id = %(id)s AND g.uid = %(uid)s AND g.id = t.gid
              AND t.removed_at IS NULL
            RETURNING t.*
            """,
            {**task.model_dump(), "uid": uid},
        )
        return cursor.fetchone()
    
def complete_task(conn: Connection, task_id: int, uid: int) -> Task | None:
    """Mark a task completed and start its undo window. None if it is missing,
    not the user's, or already removed, so a task can't be completed twice."""
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            UPDATE tasks t
            SET status = TRUE,
                removed_at = CURRENT_TIMESTAMP,
                updated_at = CURRENT_TIMESTAMP
            FROM goals g
            WHERE t.id = %(id)s AND g.uid = %(uid)s AND g.id = t.gid
              AND t.removed_at IS NULL
            RETURNING t.*
            """,
            {"id": task_id, "uid": uid},
        )
        return cursor.fetchone()

def undo_complete(conn: Connection, task_id: int, uid: int) -> Task | None:
    """Restore a task completed or deleted in the last 5 minutes."""
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            UPDATE tasks t
            SET status = FALSE,
                removed_at = NULL,
                updated_at = CURRENT_TIMESTAMP
            FROM goals g
            WHERE t.id = %(id)s AND g.uid = %(uid)s AND g.id = t.gid
              AND t.removed_at > CURRENT_TIMESTAMP - INTERVAL '5 minutes'
            RETURNING t.*
            """,
            {"uid": uid, "id": task_id},
        )
        return cursor.fetchone()

def delete_task(conn: Connection, task_id: int, uid: int) -> bool:
    """Hide a task and start its undo window; the purge loop deletes the row."""
    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE tasks t
            SET removed_at = CURRENT_TIMESTAMP,
                updated_at = CURRENT_TIMESTAMP
            FROM goals g
            WHERE (t.id = %(task)s OR t.parent_id = %(task)s)
              AND g.uid = %(uid)s AND g.id = t.gid
              AND t.removed_at IS NULL
            """,
            {"task": task_id, "uid": uid}
        )
        return cursor.rowcount > 0


def lock_task_root(conn: Connection, task_id: int, uid: int) -> Task | None:
    """Lock the top-level task before modifying it or any of its subtasks."""
    with conn.cursor(row_factory=class_row(Task)) as cursor:
        cursor.execute(
            """
            SELECT root.* FROM tasks t
            JOIN goals g ON g.id = t.gid
            JOIN tasks root ON root.id = COALESCE(t.parent_id, t.id)
            WHERE t.id = %s AND g.uid = %s
            FOR UPDATE OF root
            """,
            (task_id, uid),
        )
        return cursor.fetchone()


def has_open_subtasks(conn: Connection, parent_id: int, uid: int) -> bool:
    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT EXISTS (
                SELECT 1 FROM tasks t
                JOIN goals g ON g.id = t.gid
                WHERE t.parent_id = %s AND g.uid = %s AND t.removed_at IS NULL
            ) AS has_open_subtasks
            """,
            (parent_id, uid),
        )
        return cursor.fetchone()["has_open_subtasks"]


def restore_subtasks(conn: Connection, parent_id: int, uid: int, removed_at: datetime) -> None:
    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE tasks t
            SET removed_at = NULL, updated_at = CURRENT_TIMESTAMP
            FROM goals g
            WHERE t.parent_id = %s AND g.uid = %s AND g.id = t.gid
              AND t.removed_at = %s AND NOT t.status
            """,
            (parent_id, uid, removed_at),
        )
