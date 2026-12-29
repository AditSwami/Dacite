from datetime import datetime

from psycopg import Connection
from psycopg.rows import class_row

from Logs.Models import DateMap, Log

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
            "INSERT INTO task_logs (creation_time, completion_time, gid, uid, tid) "
            "VALUES (%(creation_time)s, %(completion_time)s, %(gid)s, %(uid)s, %(tid)s)",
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