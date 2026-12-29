from psycopg.rows import class_row

from Inbox.Model import MessageCreate, MessagePublic, MessageUpdate
from psycopg import Connection


def count_messages(conn: Connection, uid: int) -> int:
    with conn.cursor() as cursor:
        cursor.execute(
            """
            SELECT uid, COUNT(*) AS count 
            FROM "inbox"
            WHERE uid = %s
            GROUP BY uid
            """,
            (uid, )
        )
        return cursor.fetchone()[0] if cursor.fetchone() else 0 # type: ignore

def create_message(conn: Connection, uid: int, message: MessageCreate) -> MessagePublic | None:
    with conn.cursor(row_factory=class_row(MessagePublic)) as cursor:
        cursor.execute(
            """
            INSERT INTO "inbox" (uid, gid, title, description, deadline)
            SELECT %(uid)s, %(gid)s, %(title)s, %(description)s, %(deadline)s
            FROM goals g
            WHERE g.uid = %(uid)s AND g.id = %(gid)s
            RETURNING *
            """,
            {**message.model_dump(), "uid": uid}
        )
        return cursor.fetchone()
    
def get_message(conn: Connection, uid: int, message_id: int) -> MessagePublic | None:
    with conn.cursor(row_factory=class_row(MessagePublic)) as cursor:
        cursor.execute(
            """
            SELECT * FROM "inbox"
            WHERE uid = %(uid)s AND id = %(message_id)s
            """,
            {"uid": uid, "message_id": message_id}
        )
        return cursor.fetchone() 
    
def get_all_messages(conn: Connection, uid: int) -> list[MessagePublic]:
    with conn.cursor(row_factory=class_row(MessagePublic)) as cursor:
        cursor.execute(
            """
            SELECT * FROM "inbox"
            WHERE uid = %(uid)s
            ORDER BY created_at DESC, id DESC
            """,
            {"uid": uid}
        )
        return cursor.fetchall() 
    
def update_message(conn: Connection, uid: int, message: MessageUpdate) -> MessagePublic | None:
    """Update a message, only if it belongs to `uid`. None fields are left unchanged."""
    with conn.cursor(row_factory=class_row(MessagePublic)) as cursor:
        cursor.execute(
            """
            UPDATE "inbox"
            SET title = COALESCE(%(title)s, title),
                description = COALESCE(%(description)s, description),
                deadline = COALESCE(%(deadline)s, deadline),
                read = COALESCE(%(read)s, read)
            WHERE uid = %(uid)s AND id = %(id)s
            RETURNING *
            """,
            {**message.model_dump(), "uid": uid}
        )
        return cursor.fetchone()
    
def mark_unread(conn: Connection, uid: int, message_id: int) -> bool:
    with conn.cursor() as cursor:
        cursor.execute(
            """
            UPDATE "inbox"
            SET read = NULL
            WHERE uid = %(uid)s AND id = %(message_id)s
            """,
            {"uid": uid, "message_id": message_id}
        )
        return cursor.rowcount > 0
    
def delete_message(conn: Connection, uid: int, message_id: int) -> bool:
    with conn.cursor(row_factory=class_row(MessagePublic)) as cursor:
        cursor.execute(
            """
            DELETE FROM "inbox"
            WHERE uid = %(uid)s AND id = %(message_id)s
            """,
            {"uid": uid, "message_id": message_id}
        )
        return cursor.rowcount > 0 
    