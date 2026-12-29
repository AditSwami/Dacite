from datetime import datetime, timezone

from psycopg import Connection

from Core.Service.Exceptions.Exceptions import ValidationException, ValueNotFoundException
from Goals.Repo import Repo as goals_repo
from Logs.Models import HeatMap, PublicHeatMap, GoalMap, PublicGoalMap, Log
from Logs.Models import CompletedTask, GoalReview, PublicReview, ReviewRange
import Logs.Repo.Repo as repo


def check_range(heat_map: HeatMap) -> None:
    """422 if the range ends before it starts. Dates without a timezone count as UTC, as in the database."""
    def as_utc(d: datetime) -> datetime:
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)

    if as_utc(heat_map.end_date) < as_utc(heat_map.start_date):
        raise ValidationException("end_date must not be before start_date")


class LogService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn

    def get_month_heatmap(self, heat_map: HeatMap, uid: int) -> PublicHeatMap:
        check_range(heat_map)
        repo_res = repo.get_heat_map(self.conn, uid, heat_map.start_date, heat_map.end_date)
        return PublicHeatMap(**heat_map.model_dump(), heatmap=repo_res)

    def get_goal_heatmap(self, goalmap: GoalMap, uid: int) -> PublicGoalMap:
        check_range(goalmap)
        # 404 if the goal doesn't exist or belongs to another user
        if goals_repo.get_goal(self.conn, goalmap.gid, uid) is None:
            raise ValueNotFoundException(message="Goal not found")
        repo_res = repo.get_goal_map(self.conn, uid, goalmap.gid, goalmap.start_date, goalmap.end_date)
        return PublicGoalMap(**goalmap.model_dump(), heatmap=repo_res)

    def get_review(self, review: ReviewRange, uid: int) -> PublicReview:
        if not review.previous_start < review.start < review.end:
            raise ValidationException("previous_start, start and end must be in increasing order")
        rows = repo.get_review_goals(self.conn, uid, review)
        tasks: dict[int, list[CompletedTask]] = {}
        for row in repo.get_review_tasks(self.conn, uid, review):
            tasks.setdefault(row["gid"], []).append(CompletedTask.model_validate(row))
        goals = [
            GoalReview(**row, count=len(tasks.get(row["gid"], [])), tasks=tasks.get(row["gid"], []))
            for row in rows
        ]
        return PublicReview(
            **review.model_dump(),
            total=sum(g.count for g in goals),
            previous_total=sum(g.previous_count for g in goals),
            goals=goals,
        )

    def add_log(self, log: Log) -> None:
        repo.add_log(self.conn, log)
        
    def remove_log(self, task_id: int) -> bool:
        """Remove a task's log. False if it had none."""
        return repo.remove_log(self.conn, task_id=task_id)
        
