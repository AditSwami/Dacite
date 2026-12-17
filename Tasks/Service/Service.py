from psycopg import Connection

class TaskService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn