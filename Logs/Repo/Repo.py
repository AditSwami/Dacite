from datetime import datetime

from psycopg import Connection
from psycopg.rows import class_row

from Logs.Models import HeatMap, DateMap

def get_heatmap(conn: Connection, uid: int, start: datetime, end: datetime) -> list[DateMap]:
    with conn.cursor(row_factory=class_row(DateMap)) as cursor:
        cursor.execute(HEATMAP, {"uid": uid, "start": start, "end": end})
        return cursor.fetchall()


HEATMAP = """
select d, COUNT(tid) as tasks
where uid = %(uid)s
from generate_series(%(start)s::date, %(end)s::date, '1 day'::interval) as d
left join task_logs tl on d::date = tl.completion_time::date
group by d
order by d
"""

