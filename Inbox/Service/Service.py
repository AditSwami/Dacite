import os
from dotenv import load_dotenv
from psycopg import Connection
from Inbox.Model import MessageCreate, MessagePublic, MessageUpdate
import Inbox.Repo.Repo as inbox_repo
from Tasks.Service.Service import TaskService
import Core.Service.Exceptions.Exceptions as ex
from Tasks.Models import Task, TaskCreate

load_dotenv()

MESSAGE_LIMIT = int(os.getenv("MESSAGE_LIMIT", 10))

class InboxService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn
        self.tse = TaskService(conn=self.conn)
        
    def create_message(self, uid: int, message: MessageCreate) -> MessagePublic:
        messages = inbox_repo.check_space(self.conn, uid=uid)
        if messages == MESSAGE_LIMIT:
            raise ex.TaskLimitExceededException("Exceeded limit on messages")
        res = inbox_repo.create_message(self.conn, uid=uid, message=message)
        if res is None:
            raise ex.AppException("Message creation failed")
        return res
    
    def get_message(self, uid: int, message_id: int) -> MessagePublic:
        res = inbox_repo.get_message(self.conn, uid=uid, message_id=message_id)
        if res is None:
            raise ex.ValueNotFoundException("Message does not exist")
        return res
    
    def get_all_messages(self, uid: int) -> list[MessagePublic]:
        res = inbox_repo.get_all_messages(self.conn, uid=uid)
        if res is None:
            raise ex.ValueNotFoundException("No tasks were found")
        return res
    
    def update_message(self, uid: int, message: MessageUpdate) -> MessagePublic:
        res = inbox_repo.update_message(self.conn, uid=uid, message=message)
        if res is None:
            raise ex.ValueNotFoundException("Message does not exist")
        return res
    
    def mark_unread(self, uid: int, message_id: int):
        res = inbox_repo.mark_unread(self.conn, uid=uid, message_id=message_id)
        if not res:
            raise ex.AppException("Couldn't mark message as unread")
    
    def delete_message(self, uid: int, message_id: int) -> bool:
        res = inbox_repo.delete_message(self.conn, uid=uid, message_id=message_id)
        if not res:
            raise ex.ValueNotFoundException("Message does not exist")
        return res
        
    def accept_message(self, uid: int, message: MessagePublic) -> Task:
        res = inbox_repo.delete_message(self.conn, uid=uid, message_id=message.id)
        if not res:
            raise ex.ValueNotFoundException("Message not found")
        task_create = TaskCreate(**message.model_dump())
        task = self.tse.create_task(task=task_create, uid=uid)
        return task