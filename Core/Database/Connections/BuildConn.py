import os
import psycopg
from psycopg.rows import DictRow, dict_row

DB_URL = os.getenv("DB_URL", "")


def build_conn() -> psycopg.Connection[DictRow]:
    conn = psycopg.Connection[DictRow].connect(DB_URL, row_factory=dict_row)
    return conn

def close_conn(conn: psycopg.Connection):
    conn.close()