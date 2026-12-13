from Core.Service.Exceptions.Exceptions import AppException, ValueNotFoundException
from Goals.Models import GoalCreate, GoalUpdate, Goal
from Goals.Repo import Repo


class GoalsService:
    def __init__(self, db_connection):
        self.db_connection = db_connection

    def get_goals(self, uid: int) -> list[Goal]:
        res = Repo.get_goals(self.db_connection, uid)
        if res is None:
            raise ValueNotFoundException(
                message="No goals found for the user",
            )
        return res
    
    def get_goal(self, goal_id: int, uid: int) -> Goal:
        res = Repo.get_goal(self.db_connection, goal_id, uid)
        if res is None:
            raise ValueNotFoundException(
                message="Goal not found",
            )
        return res
    
    def create_goal(self, goal: GoalCreate) -> Goal:
        res = Repo.create_goal(self.db_connection, goal)
        if res is None:
            raise AppException(
                message="Failed to create goal",
                code="goal_create_failed",
                status_code=500,
            )
        return res

    def update_goal(self, goal: GoalUpdate, uid: int) -> Goal:
        res = Repo.update_goal(self.db_connection, goal, uid)
        if res is None:
            raise ValueNotFoundException(
                message="Goal not found",
            )
        return res

    def delete_goal(self, goal_id: int, uid: int) -> bool:
        res = Repo.delete_goal(self.db_connection, goal_id, uid)
        if not res:
            raise AppException(
                message="Failed to delete goal",
                code="goal_delete_failed",
                status_code=500,
            )
        return res