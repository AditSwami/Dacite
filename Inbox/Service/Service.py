import os
from dotenv import load_dotenv
from psycopg import Connection
from pydantic import ValidationError
from Inbox.Model import MessageCreate, MessagePublic, MessageUpdate
import Inbox.Repo.Repo as inbox_repo
from Tasks.Service.Service import TaskService
import Core.Service.Exceptions.Exceptions as ex
from Tasks.Models import Task, TaskCreate
from Users.Repo import Repo as users_repo

load_dotenv()

MESSAGE_LIMIT = int(os.getenv("MESSAGE_LIMIT", 10))

class InboxService:
    def __init__(self, conn: Connection) -> None:
        self.conn = conn
        self.tse = TaskService(conn=self.conn)
        
    def create_message(self, uid: int, message: MessageCreate) -> MessagePublic:
        with self.conn.transaction():
            # Without the lock, parallel requests all count the same messages and all insert.
            users_repo.lock_user(self.conn, uid)
            if inbox_repo.count_messages(self.conn, uid=uid) >= MESSAGE_LIMIT:
                raise ex.TaskLimitExceededException("Exceeded limit on messages")
            res = inbox_repo.create_message(self.conn, uid=uid, message=message)
        if res is None:
            raise ex.ValueNotFoundException("Goal not found")
        return res
    
    def get_message(self, uid: int, message_id: int) -> MessagePublic:
        res = inbox_repo.get_message(self.conn, uid=uid, message_id=message_id)
        if res is None:
            raise ex.ValueNotFoundException("Message does not exist")
        return res
    
    def get_all_messages(self, uid: int) -> list[MessagePublic]:
        return inbox_repo.get_all_messages(self.conn, uid=uid)
    
    def update_message(self, uid: int, message: MessageUpdate) -> MessagePublic:
        res = inbox_repo.update_message(self.conn, uid=uid, message=message)
        if res is None:
            raise ex.ValueNotFoundException("Message does not exist")
        return res
    
    def mark_unread(self, uid: int, message_id: int):
        res = inbox_repo.mark_unread(self.conn, uid=uid, message_id=message_id)
        if not res:
            raise ex.ValueNotFoundException("Message does not exist")
    
    def delete_message(self, uid: int, message_id: int) -> bool:
        res = inbox_repo.delete_message(self.conn, uid=uid, message_id=message_id)
        if not res:
            raise ex.ValueNotFoundException("Message does not exist")
        return res
        
    def accept_message(self, uid: int, message: MessagePublic) -> Task:
        res = inbox_repo.delete_message(self.conn, uid=uid, message_id=message.id)
        if not res:
            raise ex.ValueNotFoundException("Message does not exist")
        # Any error below also undoes the delete: the request's transaction is rolled back.
        try:
            task_create = TaskCreate(**message.model_dump())
        except ValidationError as e:
            raise ex.ValidationException(
                "Message can't be turned into a task",
                details=ex.format_errors(e.errors()),
            ) from e
        task = self.tse.create_task(task=task_create, uid=uid)
        return task