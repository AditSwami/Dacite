from psycopg import Connection

from Inbox.Model import MessageCreate, MessagePublic

class InboxService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn
        
    def create_message(self, uid: int, message: MessageCreate) -> MessagePublic:
        pass