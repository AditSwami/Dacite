from psycopg.rows import class_row

from Goals.Models import Goal, GoalCreate, GoalUpdate


def create_goal(conn, goal: GoalCreate) -> Goal:
    with conn.cursor(row_factory=class_row(Goal)) as cursor:
        cursor.execute(
            "INSERT INTO goals (title, description, deadline, status, uid) VALUES (%s, %s, %s, %s, %s) RETURNING *",
            (goal.title, goal.description, goal.deadline, goal.status, goal.uid),
        )
        return cursor.fetchone()
    
def get_goals(conn, uid: int) -> list[Goal]:
    with conn.cursor(row_factory=class_row(Goal)) as cursor:
        cursor.execute("SELECT * FROM goals WHERE uid = %s", (uid,))
        return cursor.fetchall()

def get_goal(conn, goal_id: int, uid: int) -> Goal | None:
    with conn.cursor(row_factory=class_row(Goal)) as cursor:
        cursor.execute("SELECT * FROM goals WHERE id = %s AND uid = %s", (goal_id, uid))
        return cursor.fetchone()
    
def update_goal(conn, goal_data: GoalUpdate, uid: int) -> Goal | None:
    with conn.cursor(row_factory=class_row(Goal)) as cursor:
        cursor.execute(
            "UPDATE goals SET title = COALESCE(%s, title), description = COALESCE(%s, description), deadline = COALESCE(%s, deadline), status = COALESCE(%s, status), updated_at = CURRENT_TIMESTAMP WHERE id = %s AND uid = %s RETURNING *",
            (goal_data.title, goal_data.description, goal_data.deadline, goal_data.status, goal_data.id, uid),
        )
        return cursor.fetchone()
    
def delete_goal(conn, goal_id: int, uid: int) -> bool:
    with conn.cursor(row_factory=class_row(Goal)) as cursor:
        # Removed tasks waiting to be purged still reference the goal and would block this.
        cursor.execute(
            """
            DELETE FROM tasks t
            USING goals g
            WHERE g.id = t.gid AND g.id = %s AND g.uid = %s AND t.removed_at IS NOT NULL
            """,
            (goal_id, uid),
        )
        cursor.execute("DELETE FROM goals WHERE id = %s AND uid = %s", (goal_id, uid))
        return cursor.rowcount > 0