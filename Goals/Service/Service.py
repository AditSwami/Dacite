from Core.Service.Exceptions.Exceptions import AppException, ValueNotFoundException
from Goals.Models import GoalCreate, GoalUpdate, Goal, GoalPublic
from Goals.Repo import Repo


def to_public(goal: Goal) -> GoalPublic:
    """Drop fields the client must not see (uid)."""
    return GoalPublic.model_validate(goal, from_attributes=True)


class GoalsService:
    def __init__(self, db_connection):
        self.db_connection = db_connection

    def get_goals(self, uid: int) -> list[GoalPublic]:
        res = Repo.get_goals(self.db_connection, uid)
        if res is None:
            raise ValueNotFoundException(
                message="No goals found for the user",
            )
        return [to_public(g) for g in res]
    
    def get_goal(self, goal_id: int, uid: int) -> GoalPublic:
        res = Repo.get_goal(self.db_connection, goal_id, uid)
        if res is None:
            raise ValueNotFoundException(
                message="Goal not found",
            )
        return to_public(res)
    
    def create_goal(self, goal: GoalCreate) -> GoalPublic:
        res = Repo.create_goal(self.db_connection, goal)
        if res is None:
            raise AppException(
                message="Failed to create goal",
                code="goal_create_failed",
                status_code=500,
            )
        return to_public(res)

    def update_goal(self, goal: GoalUpdate, uid: int) -> GoalPublic:
        res = Repo.update_goal(self.db_connection, goal, uid)
        if res is None:
            raise ValueNotFoundException(
                message="Goal not found",
            )
        return to_public(res)

    def delete_goal(self, goal_id: int, uid: int) -> bool:
        res = Repo.delete_goal(self.db_connection, goal_id, uid)
        if not res:
            raise AppException(
                message="Failed to delete goal",
                code="goal_delete_failed",
                status_code=500,
            )
        return res