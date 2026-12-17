from datetime import datetime

from psycopg import Connection

from Logs.Models import HeatMap, PublicHeatMap
import Logs.Repo.Repo as repo

class LogService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn
    
    def get_month_heatmap(self, heat_map: HeatMap) -> PublicHeatMap:
        repo_res = repo.get_heatmap(self.conn, heat_map.uid, heat_map.start_date, heat_map.end_date)
        res = PublicHeatMap(**heat_map.model_dump(), heatmap=repo_res)
        return res