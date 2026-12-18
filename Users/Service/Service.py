from Core.Service.Exceptions.Exceptions import AppException, UnauthorizedException, ValueNotFoundException
from Users import Models as user_mdls
from Users.Repo import Repo
from Core.Service.Security.PasswordHasher import ph
from Core.Service.Security.Auth.Auth import encode_uid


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
        return user_mdls.UserAuth(**u.model_dump(), access_token=encode_uid(str(u.id)))
    
    def get_user(self, username: str, password: str) -> user_mdls.UserAuth:
        u = Repo.get_user(self.conn, username)
        if u is not None:
            try:
                ph.verify(u.password, password)
                return user_mdls.UserAuth(**u.model_dump(), access_token=encode_uid(str(u.id)))
            except:
                raise UnauthorizedException(
                    message="Invalid credentials",
                )
        else:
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
