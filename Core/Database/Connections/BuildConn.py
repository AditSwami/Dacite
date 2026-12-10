import os
import psycopg

DB_URL = os.getenv("DB_URL")


def build_conn() -> psycopg.Connection:
    conn = psycopg.connect(DB_URL, row_factory=psycopg.rows.dict_row)
    return conn

def close_conn(conn: psycopg.Connection):
    conn.close()