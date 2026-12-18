from datetime import datetime

from psycopg import Connection
from psycopg.rows import class_row, scalar_row

from Tasks.Models import Task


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


def db_now(conn: Connection) -> datetime:
    """Current time on the database clock, the same clock that fills created_at."""
    with conn.cursor(row_factory=scalar_row) as cursor:
        cursor.execute("SELECT LOCALTIMESTAMP")
        return cursor.fetchone()


def delete_task(conn: Connection, task_id: int) -> None:
    conn.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
