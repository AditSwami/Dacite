from psycopg import Connection, sql
from psycopg.rows import class_row
from psycopg.errors import ForeignKeyViolation, UniqueViolation as uv
from Core.Service.Exceptions import Exceptions as ex
from Users.Models import User, UserCreate, UserStats, UserUpdate


def create_user(conn: Connection, user: UserCreate) -> User | None:
    try: 
        with conn.cursor(row_factory=class_row(User)) as cursor:
            cursor.execute(sql.SQL("INSERT INTO users (username, password) VALUES (%s, %s) RETURNING *"), (user.username, user.password))
            return cursor.fetchone()
    except uv as e:
        raise ex.UniqueValueException(
            message=f"Username '{user.username}' already exists",
            code="username_taken",
            status_code=409,
        ) from e

def get_user(conn: Connection, username: str) -> User | None:
    with conn.cursor(row_factory=class_row(User)) as cursor:
        cursor.execute(sql.SQL("SELECT * FROM users WHERE username = %s"), (username,))
        return cursor.fetchone()

def get_user_refresh_token(conn: Connection, uid: int) -> User | None:
    with conn.cursor(row_factory=class_row(User)) as cursor:
        cursor.execute(sql.SQL("SELECT * FROM users WHERE id = %s"), (uid,))
        return cursor.fetchone()
    
def lock_user(conn: Connection, uid: int) -> None:
    """Lock the user's row until the transaction ends. Take it before counting toward a
    per-user limit, so parallel requests can't all pass the check."""
    with conn.cursor() as cursor:
        cursor.execute("SELECT 1 FROM users WHERE id = %s FOR UPDATE", (uid,))

def update_user(conn: Connection, uid: int, user_update: UserUpdate) -> User | None:
    try:
        with conn.cursor(row_factory=class_row(User)) as cursor:
            cursor.execute("UPDATE users SET username = COALESCE(%s, username), password = COALESCE(%s, password), updated_at = CURRENT_TIMESTAMP WHERE id = %s RETURNING *",
                        (user_update.username, user_update.password, uid))
            return cursor.fetchone()
    except uv as e:
        raise ex.UniqueValueException(
            message=f"Username '{user_update.username}' already exists",
            code="username_taken",
            status_code=409,
        ) from e

def get_stats(conn: Connection, uid: int) -> UserStats:
    # One query, so all four counts come from the same moment.
    with conn.cursor(row_factory=class_row(UserStats)) as cursor:
        cursor.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM goals WHERE uid = %(uid)s AND status = 'closed') AS goals_completed,
                -- counted from the logs: completed tasks are purged from "tasks"
                (SELECT COUNT(*) FROM task_logs WHERE uid = %(uid)s) AS tasks_completed,
                (SELECT COUNT(*) FROM goals WHERE uid = %(uid)s AND status = 'active') AS active_goals,
                (SELECT COUNT(*) FROM tasks t
                    JOIN goals g ON g.id = t.gid
                    WHERE g.uid = %(uid)s AND g.status = 'active'
                      AND t.status = FALSE AND t.removed_at IS NULL) AS ongoing_tasks
            """,
            {"uid": uid},
        )
        return cursor.fetchone()

def get_photo(conn: Connection, uid: int) -> bytes | None:
    with conn.cursor() as cursor:
        cursor.execute("SELECT photo FROM user_photos WHERE uid = %s", (uid,))
        row = cursor.fetchone()
        return row["photo"] if row else None

def set_photo(conn: Connection, uid: int, photo: bytes) -> None:
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO user_photos (uid, photo) VALUES (%s, %s)
                ON CONFLICT (uid) DO UPDATE SET photo = EXCLUDED.photo, updated_at = CURRENT_TIMESTAMP
                """,
                (uid, photo),
            )
    except ForeignKeyViolation as e:
        # The token is valid but its user no longer exists.
        raise ex.ValueNotFoundException(message="User not found", code="user_not_found") from e

def delete_photo(conn: Connection, uid: int) -> None:
    with conn.cursor() as cursor:
        cursor.execute("DELETE FROM user_photos WHERE uid = %s", (uid,))
