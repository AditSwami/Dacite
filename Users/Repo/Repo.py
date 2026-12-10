from psycopg import Connection, sql
from Users.Repo.Models import UserRecord, UserInsert, UserUpdate


def create_user(conn: Connection, user: UserInsert) -> UserRecord:
    with conn.cursor() as cursor:
        cursor.execute(sql.SQL("INSERT INTO users (username, password) VALUES (%s, %s) RETURNING *"), (user.username, user.password))
        return UserRecord.model_validate(cursor.fetchone())