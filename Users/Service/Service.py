import argon2

from Core.Service.Exceptions.Exceptions import AppException, UnauthorizedException, ValueNotFoundException
from Users import Models as user_mdls
from Users.Repo import Repo
from Core.Service.Security.PasswordHasher import ph
from Core.Service.Security.Auth.Auth import create_access_token, create_refresh_token

# Checked when a username doesn't exist, so that answer takes as long as a wrong password.
DUMMY_HASH = ph.hash("no user has this password")


class UserService:
    def __init__(self, conn):
        self.conn = conn

    def create_user(self, user: user_mdls.UserCreate) -> user_mdls.UserAuth:
        user.password = ph.hash(user.password)
        u = Repo.create_user(self.conn, user)
        if u is None:
            raise AppException(
                message="Failed to create user",
                code="user_create_failed",
                status_code=500,
            )
        return user_mdls.UserAuth(**u.model_dump(), access_token=create_access_token(str(u.id)), refresh_token=create_refresh_token(str(u.id)))
    
    def get_user(self, user: user_mdls.UserLogin) -> user_mdls.UserAuth:
        u = Repo.get_user(self.conn, user.username)
        try:
            ph.verify(u.password if u is not None else DUMMY_HASH, user.password)
        except (argon2.exceptions.VerificationError, argon2.exceptions.InvalidHashError) as e:
            raise UnauthorizedException(
                message="Invalid credentials",
            ) from e
        if u is None:
            # Same answer as a wrong password, so logins can't reveal which usernames exist.
            raise UnauthorizedException(
                message="Invalid credentials",
            )
        return user_mdls.UserAuth(**u.model_dump(), access_token=create_access_token(str(u.id)), refresh_token=create_refresh_token(str(u.id)))

    def get_user_refresh_token(self, uid: int) -> user_mdls.UserAuth:
        u = Repo.get_user_refresh_token(self.conn, uid)
        if u is not None:
            return user_mdls.UserAuth(**u.model_dump(), access_token=create_access_token(str(u.id)), refresh_token=create_refresh_token(str(u.id)))
        raise ValueNotFoundException(
                message="User not found",
                code="user_not_found",
                status_code=404,
            )

    def update_user(self, uid: int, user_update: user_mdls.UserUpdate) -> user_mdls.UserPublic:
        if user_update.password is not None:
            user_update.password = ph.hash(user_update.password)
        u = Repo.update_user(self.conn, uid, user_update)
        if u is None:
            raise ValueNotFoundException(
                message="User not found",
                code="user_not_found",
                status_code=404,
            )
        return user_mdls.UserPublic.model_validate(u, from_attributes=True)
