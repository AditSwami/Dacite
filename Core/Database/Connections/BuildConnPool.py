import os
from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

load_dotenv(".env.development")  # Load environment variables from .env file

DB_URL = os.getenv("DB_URL", "")

pool = ConnectionPool(
    conninfo=DB_URL,
    # Every session runs in UTC, so CURRENT_DATE, ::date and returned datetimes are UTC.
    kwargs={"row_factory": dict_row, "options": "-c timezone=UTC"},
    # Replace stale connections before handing them to requests.
    check=ConnectionPool.check_connection,
    open=False,
    min_size=2,
    max_size=10,
    )