
from fastapi import Depends
from typing import Annotated
from psycopg import Connection
from Core.Database.Connections.BuildConnPool import pool

def get_db_conn():
    with pool.connection() as conn:
        yield conn
        
dbCon = Annotated[Connection, Depends(get_db_conn, scope="function")]