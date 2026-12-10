from Core.Database.Connections.BuildConn import build_conn, close_conn
from Users.Service.Models import User

def create_user(user: User):
    conn = build_conn()