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
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        # CREATE TABLE IF NOT EXISTS skips tables that already exist, so add
        # the column to databases created before updated_at was introduced.
        self.conn.execute(
            'ALTER TABLE "users" ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP'
        )

    def goals(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS  "goals" (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                uid INTEGER NOT NULL REFERENCES "users" (id),
                title VARCHAR(50) NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'queued' CHECK (status IN ('queued', 'active', 'closed')),
                deadline TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        # CREATE TABLE IF NOT EXISTS skips existing tables, so add the column to
        # databases created before status was introduced (existing goals become 'queued').
        self.conn.execute(
            """
            ALTER TABLE "goals" ADD COLUMN IF NOT EXISTS
                status TEXT NOT NULL DEFAULT 'queued' CHECK (status IN ('queued', 'active', 'closed'))
            """
        )
        # 'done' was renamed to 'closed': drop the old rule, move existing rows
        # over, then put the rule back with the current list. Safe to run every start.
        self.conn.execute('ALTER TABLE "goals" DROP CONSTRAINT IF EXISTS goals_status_check')
        self.conn.execute("UPDATE \"goals\" SET status = 'closed' WHERE status = 'done'")
        self.conn.execute(
            """
            ALTER TABLE "goals" ADD CONSTRAINT goals_status_check
                CHECK (status IN ('queued', 'active', 'closed'))
            """
        )

    def tasks(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS  "tasks" (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                gid INTEGER NOT NULL REFERENCES "goals" (id),
                title VARCHAR(50) NOT NULL,
                description TEXT,
                status BOOLEAN NOT NULL DEFAULT FALSE,
                deadline TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        # Bring databases created before these changes up to date:
        # rename name -> title (Postgres has no RENAME COLUMN IF EXISTS) ...
        self.conn.execute(
            """
            DO $$
            BEGIN
                IF EXISTS (
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'tasks' AND column_name = 'name'
                ) THEN
                    ALTER TABLE "tasks" RENAME COLUMN name TO title;
                END IF;
            END $$
            """
        )
        # ... and add updated_at and removed_at (set when a task is completed or deleted).
        self.conn.execute(
            """
            ALTER TABLE "tasks" 
            ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ADD COLUMN IF NOT EXISTS removed_at TIMESTAMP
            """
        )

    def task_logs(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS  "task_logs" (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                uid INTEGER NOT NULL,
                gid INTEGER NOT NULL,
                tid INTEGER NOT NULL,
                creation_time TIMESTAMP NOT NULL,
                completion_time TIMESTAMP NOT NULL
            )
            """
        )
        # Logs outlive their task (tasks are deleted once completed), so a log
        # stores its user and goal itself and tid no longer points at a live row.
        # Bring databases created before this change up to date:
        self.conn.execute('ALTER TABLE "task_logs" ADD COLUMN IF NOT EXISTS gid INTEGER')
        # fill gid for old logs whose task still exists ...
        self.conn.execute(
            """
            UPDATE "task_logs" tl SET gid = t.gid
            FROM "tasks" t
            WHERE t.id = tl.tid AND tl.gid IS NULL
            """
        )
        self.conn.execute('ALTER TABLE "task_logs" ALTER COLUMN gid SET NOT NULL')
        # ... and drop the foreign key, which would block deleting a completed task.
        self.conn.execute('ALTER TABLE "task_logs" DROP CONSTRAINT IF EXISTS task_logs_tid_fkey')
        # Same for uid: add it, fill it from the log's goal, then make it required.
        self.conn.execute('ALTER TABLE "task_logs" ADD COLUMN IF NOT EXISTS uid INTEGER')
        self.conn.execute(
            """
            UPDATE "task_logs" tl SET uid = g.uid
            FROM "goals" g
            WHERE g.id = tl.gid AND tl.uid IS NULL
            """
        )
        self.conn.execute('ALTER TABLE "task_logs" ALTER COLUMN uid SET NOT NULL')