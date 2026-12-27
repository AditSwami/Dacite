from psycopg import Connection


def purge_tasks_db(conn: Connection) -> None:
    """Permanently delete tasks whose 5 minute undo window has passed."""
    with conn.cursor() as cursor:
        cursor.execute(
            """
            DELETE FROM tasks 
            WHERE removed_at <= CURRENT_TIMESTAMP - INTERVAL '5 minutes'
            """
        )