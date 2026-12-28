import os
from dotenv import load_dotenv
from psycopg import Connection
from Inbox.Model import MessageCreate, MessagePublic, MessageUpdate
import Inbox.Repo.Repo as repo
import Core.Service.Exceptions.Exceptions as ex

load_dotenv()

MESSAGE_LIMIT = int(os.getenv("MESSAGE_LIMIT", 10))

class InboxService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn
        
    def create_message(self, uid: int, message: MessageCreate) -> MessagePublic:
        messages = repo.check_space(self.conn, uid=uid)
        if messages == MESSAGE_LIMIT:
            raise ex.TaskLimitExceededException("Exceeded limit on messages")
        res = repo.create_message(self.conn, uid=uid, message=message)
        if res is None:
            raise ex.AppException("Message creation failed")
        return res
    
    def get_message(self, uid: int, message_id: int) -> MessagePublic:
        res = repo.get_message(self.conn, uid=uid, message_id=message_id)
        if res is None:
            raise ex.ValueNotFoundException("Message does not exist")
        return res
    
    def get_all_messages(self, uid: int) -> list[MessagePublic]:
        res = repo.get_all_messages(self.conn, uid=uid)
        if res is None:
            raise ex.ValueNotFoundException("No tasks were found")
        return res
    
    def update_message(self, uid: int, message_id: int, message: MessageUpdate) -> MessagePublic:
        res = repo.update_message(self.conn, uid=uid, message_id=message_id, message=message)
        if res is None:
            raise ex.ValueNotFoundException("Message does not exist")
        return res
    
    def delete_message(self, uid: int, message_id: int) -> bool:
        res = repo.delete_message(self.conn, uid=uid, message_id=message_id)
        if not res:
            raise ex.ValueNotFoundException("Message does not exist")
        return res
        
    #TODO
    def accept_message(self):
        pass