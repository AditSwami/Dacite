from psycopg import Connection

class InboxService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn