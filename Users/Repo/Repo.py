from psycopg import Connection, sql
from psycopg.rows import class_row
from psycopg.errors import UniqueViolation as uv
from Core.Service.Exceptions import Exceptions as ex
from Users.Models import User, UserCreate, UserUpdate


def create_user(conn: Connection, user: UserCreate) -> User | None:
    try: 
        with conn.cursor(row_factory=class_row(User)) as cursor:
            cursor.execute(sql.SQL("INSERT INTO users (username, password) VALUES (%s, %s) RETURNING *"), (user.username, user.password))
            return cursor.fetchone()
    except uv:
        ex.UnqiueValueException(message=f"Username '{user.username}' already exists")

def get_user(conn: Connection, user: UserCreate) -> User | None:
    with conn.cursor(row_factory=class_row(User)) as cursor:
        cursor.execute(sql.SQL("SELECT * FROM users WHERE username = %s AND password = %s"), (user.username, user.password))
        return cursor.fetchone()
    
def update_user(conn: Connection, user_update: UserUpdate) -> User | None:
    with conn.cursor(row_factory=class_row(User)) as cursor:
        cursor.execute("UPDATE users SET username = COALESCE(%s, username), password = COALESCE(%s, password) WHERE id = %s RETURNING *",
                       (user_update.username, user_update.password, user_update.id))
        return cursor.fetchone()