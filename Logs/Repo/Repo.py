from datetime import datetime

from psycopg import Connection
from psycopg.rows import class_row

from Logs.Models import DateMap, Log, ReviewRange

HEATMAP = """
select d::date as date, COUNT(tl.tid) as count
from generate_series(%(start)s::date, %(end)s::date, '1 day'::interval) as d
left join task_logs tl
    on d::date = tl.completion_time::date
    and tl.uid = %(uid)s
group by d
order by d
"""

GOALMAP = """
select d::date as date, COUNT(tl.tid) as count
from generate_series(%(start)s::date, %(end)s::date, '1 day'::interval) as d
left join task_logs tl
    on d::date = tl.completion_time::date
    and tl.uid = %(uid)s
    and tl.gid = %(gid)s
group by d
order by d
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

def get_heat_map(conn: Connection, uid: int, start: datetime, end: datetime) -> list[DateMap]:
    with conn.cursor(row_factory=class_row(DateMap)) as cursor:
        cursor.execute(HEATMAP, {"uid": uid, "start": start, "end": end})
        return cursor.fetchall()

def get_goal_map(conn: Connection, uid: int, gid: int, start: datetime, end: datetime) -> list[DateMap]:
    with conn.cursor(row_factory=class_row(DateMap)) as cursor:
        cursor.execute(GOALMAP, {"uid": uid, "gid": gid, "start": start, "end": end})
        return cursor.fetchall()
    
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