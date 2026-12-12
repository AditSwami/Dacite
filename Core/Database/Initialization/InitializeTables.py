import psycopg


class InitializeTables:
    def __init__(self, conn: psycopg.Connection) -> None:
        self.conn = conn
        self.users()
        self.goals()
        self.tasks()
        self.task_logs()
        self.conn.commit()

    def users(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS  "users" (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

    def goals(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS  "goals" (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                uid INTEGER NOT NULL REFERENCES "users" (id),
                title VARCHAR(50) NOT NULL,
                description TEXT NOT NULL,
                deadline TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

    def tasks(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS  "tasks" (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                gid INTEGER NOT NULL REFERENCES "goals" (id),
                name VARCHAR(50) NOT NULL,
                description TEXT,
                status BOOLEAN NOT NULL DEFAULT FALSE,
                deadline TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

    def task_logs(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS  "task_logs" (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                tid INTEGER NOT NULL REFERENCES "tasks" (id),
                creation_time TIMESTAMP NOT NULL,
                completion_time TIMESTAMP NOT NULL
            )
            """
        )