from psycopg import Connection, sql
from psycopg.rows import class_row
from Users.Repo.Models import UserRecord, User, UserUpdate


def create_user(conn: Connection, user: User) -> UserRecord:
    with conn.cursor() as cursor:
        cursor.execute(sql.SQL("INSERT INTO users (username, password) VALUES (%s, %s) RETURNING *"), (user.username, user.password))
        return UserRecord.model_validate(cursor.fetchone())

def get_user(conn: Connection, user: User) -> UserRecord:
    with conn.cursor(row_factory=class_row(UserRecord)) as cursor:
        cur = cursor.execute(sql.SQL("SELECT * FROM users WHERE %s AND %s"), (user.username, user.password))
        u = cur.fetchone()
        if u is None:
            raise ValueError("User not found")
        return u