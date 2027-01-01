from datetime import datetime, timezone
import os

from dotenv import load_dotenv

from Core.Service.Exceptions.Exceptions import AppException, TaskLimitExceededException, ValueNotFoundException, ValidationException
from Goals.Models import GoalCreate, GoalStatus, GoalUpdate, Goal, GoalPublic
from Goals.Repo import Repo
from Users.Repo import Repo as users_repo

load_dotenv()

ACTIVE_GOAL_LIMIT = int(os.getenv("ACTIVE_GOAL_LIMIT", 3))


def to_public(goal: Goal) -> GoalPublic:
    """Drop fields the client must not see (uid)."""
    return GoalPublic.model_validate(goal, from_attributes=True)


class GoalsService:
    def __init__(self, db_connection):
        self.db_connection = db_connection

    def get_goals(self, uid: int) -> list[GoalPublic]:
        res = Repo.get_goals(self.db_connection, uid)
        return [to_public(g) for g in res]
    
    def get_goal(self, goal_id: int, uid: int) -> GoalPublic:
        res = Repo.get_goal(self.db_connection, goal_id, uid)
        if res is None:
            raise ValueNotFoundException(
                message="Goal not found",
            )
        return to_public(res)
    
    def _check_active_limit(self, uid: int) -> None:
        """429 if the user can't have another active goal. Call with the user's row locked."""
        if Repo.count_active_goals(self.db_connection, uid) >= ACTIVE_GOAL_LIMIT:
            raise TaskLimitExceededException(
                message=f"You can have at most {ACTIVE_GOAL_LIMIT} active goals",
                code="goal_limit_reached",
            )

    def create_goal(self, goal: GoalCreate) -> GoalPublic:
        if goal.title.isspace():
            raise ValidationException("Title cannot be empty String")
        if goal.deadline < datetime.now(timezone.utc):
            raise ValidationException("Deadline cannot be in the past")
        if goal.status != GoalStatus.ACTIVE:
            return self._insert_goal(goal)
        with self.db_connection.transaction():
            users_repo.lock_user(self.db_connection, goal.uid)
            self._check_active_limit(goal.uid)
            return self._insert_goal(goal)

    def _insert_goal(self, goal: GoalCreate) -> GoalPublic:
        res = Repo.create_goal(self.db_connection, goal)
        if res is None:
            raise AppException(
                message="Failed to create goal",
                code="goal_create_failed",
                status_code=500,
            )
        return to_public(res)

    def update_goal(self, goal: GoalUpdate, uid: int) -> GoalPublic:
        if goal.title is not None and goal.title.isspace():
            raise ValidationException("Title cannot be empty String")
        if goal.status != GoalStatus.ACTIVE:
            return self._save_goal(goal, uid)
        with self.db_connection.transaction():
            users_repo.lock_user(self.db_connection, uid)
            # An already active goal takes no new slot, so editing it is always allowed.
            current = Repo.get_goal(self.db_connection, goal.id, uid)
            if current is not None and current.status != GoalStatus.ACTIVE:
                self._check_active_limit(uid)
            return self._save_goal(goal, uid)

    def _save_goal(self, goal: GoalUpdate, uid: int) -> GoalPublic:
        res = Repo.update_goal(self.db_connection, goal, uid)
        if res is None:
            raise ValueNotFoundException(
                message="Goal not found",
            )
        return to_public(res)

    def delete_goal(self, goal_id: int, uid: int) -> bool:
        res = Repo.delete_goal(self.db_connection, goal_id, uid)
        if not res:
            raise ValueNotFoundException(
                message="Goal not found",
            )
        return res