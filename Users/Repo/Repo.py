from psycopg import Connection, sql
from psycopg.rows import class_row
from Core.Service.Exceptions.Exceptions import ValueMissingException
from Users.Repo.Models import UserRecord, User, UserUpdate


def create_user(conn: Connection, user: User) -> UserRecord:
    with conn.cursor() as cursor:
        cursor.execute(sql.SQL("INSERT INTO users (username, password) VALUES (%s, %s) RETURNING *"), (user.username, user.password))
        return UserRecord.model_validate(cursor.fetchone())

def get_user(conn: Connection, user: User) -> UserRecord:
    with conn.cursor(row_factory=class_row(UserRecord)) as cursor:
        cursor.execute(sql.SQL("SELECT * FROM users WHERE %s AND %s"), (user.username, user.password))
        u = cursor.fetchone()
        if u is None:
            raise ValueMissingException("User not found")
        return u
    
def update_user(conn: Connection, user_id: int, user_update: UserUpdate) -> UserRecord:
    with conn.cursor(row_factory=class_row(UserRecord)) as cursor:
        cursor.execute("UPDATE 'users' SET username = %s, password = %s WHERE id = %s RETURNING *",
                       (user_update.username, user_update.password, user_id))
        updated_user = cursor.fetchone()
        if updated_user is None:
            raise ValueMissingException("User not found")
        return updated_user