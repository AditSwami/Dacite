from psycopg import Connection

from Core.Service.Exceptions.Exceptions import ValueNotFoundException
from Goals.Repo import Repo as goals_repo
from Logs.Models import HeatMap, PublicHeatMap, GoalMap, PublicGoalMap, Log
import Logs.Repo.Repo as repo

class LogService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn

    def get_month_heatmap(self, heat_map: HeatMap, uid: int) -> PublicHeatMap:
        repo_res = repo.get_heat_map(self.conn, uid, heat_map.start_date, heat_map.end_date)
        return PublicHeatMap(**heat_map.model_dump(), heatmap=repo_res)

    def get_goal_heatmap(self, goalmap: GoalMap, uid: int) -> PublicGoalMap:
        # 404 if the goal doesn't exist or belongs to another user
        if goals_repo.get_goal(self.conn, goalmap.gid, uid) is None:
            raise ValueNotFoundException(message="Goal not found")
        repo_res = repo.get_goal_map(self.conn, uid, goalmap.gid, goalmap.start_date, goalmap.end_date)
        return PublicGoalMap(**goalmap.model_dump(), heatmap=repo_res)

    def add_log(self, log: Log) -> None:
        repo.add_log(self.conn, log)
        
    def remove_log(self, task_id: int) -> bool:
        """Remove a task's log. False if it had none."""
        return repo.remove_log(self.conn, task_id=task_id)
        
