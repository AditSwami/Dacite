from Core.Service.Exceptions.Exceptions import AppException
from Users import Models as user_mdls
from Users.Repo import Repo

class UserService:
    def __init__(self, conn):
        self.conn = conn
        
    def create_user(self, user: user_mdls.UserCreate) -> user_mdls.User:
        u = Repo.create_user(self.conn, user)
        if u is None:
            raise AppException(message="Failed to create user")
        return u

    def get_user(self, user: user_mdls.UserCreate) -> user_mdls.User:
        u = Repo.get_user(self.conn, user)
        if u is None:
            raise AppException(message="Internal server error")
        return u

    def update_user(self, user_update: user_mdls.UserUpdate) -> user_mdls.User:
        u = Repo.update_user(self.conn, user_update)
        if u is None:
            raise AppException(message="Internal server error")
        return u