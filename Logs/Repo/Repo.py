from datetime import date, datetime

from psycopg import Connection
from psycopg.rows import class_row

from Logs.Models import DateMap, Log, ReviewRange

# The service works out where each day starts and ends in the user's time zone: Postgres
# doesn't know every zone name that Python accepts. The outer completion_time bounds
# cover the whole range, so an index on (uid, completion_time) can be used.
HEATMAP = """
select d.day as date, COUNT(tl.tid) as count
from unnest(%(days)s::date[], %(starts)s::timestamptz[], %(ends)s::timestamptz[]) as d(day, starts, ends)
left join task_logs tl
    on tl.completion_time >= d.starts
    and tl.completion_time < d.ends
    and tl.completion_time >= %(first)s
    and tl.completion_time < %(last)s
    and tl.uid = %(uid)s
    and (%(gid)s::int is null or tl.gid = %(gid)s)
group by d.day
order by d.day
"""

# Every active goal, plus any goal with a log in either period (it may no longer exist).
REVIEW_GOALS = """
with logged as (
    select gid, COUNT(*) filter (where completion_time < %(start)s) as previous_count
    from task_logs
    where uid = %(uid)s
        and completion_time >= %(previous_start)s
        and completion_time < %(end)s
    group by gid
),
shown as (
    select gid from logged
    union
    select id from goals where uid = %(uid)s and status = 'active'
)
select s.gid, g.title, coalesce(l.previous_count, 0) as previous_count
from shown s
left join logged l on l.gid = s.gid
left join goals g on g.id = s.gid and g.uid = %(uid)s
order by s.gid
"""

REVIEW_TASKS = """
select gid, tid, title, completion_time
from task_logs
where uid = %(uid)s
    and completion_time >= %(start)s
    and completion_time < %(end)s
order by completion_time desc, id desc
"""

def get_review_goals(conn: Connection, uid: int, review: ReviewRange) -> list[dict]:
    with conn.cursor() as cursor:
        cursor.execute(REVIEW_GOALS, {"uid": uid, **review.model_dump()})
        return cursor.fetchall()

def get_review_tasks(conn: Connection, uid: int, review: ReviewRange) -> list[dict]:
    with conn.cursor() as cursor:
        cursor.execute(REVIEW_TASKS, {"uid": uid, **review.model_dump()})
        return cursor.fetchall()

def get_heat_map(conn: Connection, uid: int, days: list[date], bounds: list[datetime], gid: int | None = None) -> list[DateMap]:
    """Logs per day, for one goal if `gid` is given. days[i] runs from bounds[i] up to bounds[i + 1]."""
    params = {
        "uid": uid, "gid": gid, "days": days,
        "starts": bounds[:-1], "ends": bounds[1:], "first": bounds[0], "last": bounds[-1],
    }
    with conn.cursor(row_factory=class_row(DateMap)) as cursor:
        cursor.execute(HEATMAP, params)
        return cursor.fetchall()
    
def count_logs(conn: Connection, uid: int) -> int:
    """Every task the user has ever completed: completed tasks are purged from "tasks", their logs stay."""
    with conn.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS count FROM task_logs WHERE uid = %s", (uid,))
        return cursor.fetchone()["count"]

def add_log(conn: Connection, log: Log) -> None:
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO task_logs (creation_time, completion_time, gid, uid, tid, title) "
            "VALUES (%(creation_time)s, %(completion_time)s, %(gid)s, %(uid)s, %(tid)s, %(title)s)",
            log.model_dump(),
        )

def remove_log(conn: Connection, task_id: int) -> bool:
    with conn.cursor() as cursor:
        cursor.execute(
            """
            DELETE FROM task_logs t
            WHERE t.tid = %s
            """,
            (task_id, )
            )
        return cursor.rowcount > 0