import psycopg


class InitializeTables:
    def __init__(self, conn: psycopg.Connection) -> None:
        self.conn = conn
        self.users()
        self.user_photos()
        self.goals()
        self.tasks()
        self.task_logs()
        self.inbox()
        self.use_timestamptz()
        self.indexes()
        self.conn.commit()

    def users(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS  "users" (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        # CREATE TABLE IF NOT EXISTS skips tables that already exist, so add
        # the column to databases created before updated_at was introduced.
        self.conn.execute(
            'ALTER TABLE "users" ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP'
        )

    def user_photos(self):
        # Its own table, so reading a "users" row never loads the image.
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS  "user_photos" (
                uid INTEGER PRIMARY KEY REFERENCES "users" (id) ON DELETE CASCADE,
                photo BYTEA NOT NULL,
                updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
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
                status TEXT NOT NULL DEFAULT 'queued' CHECK (status IN ('queued', 'active', 'closed')),
                deadline TIMESTAMPTZ NOT NULL,
                created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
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
                gid INTEGER NOT NULL REFERENCES "goals" (id) ON DELETE CASCADE,
                parent_id INTEGER REFERENCES "tasks" (id) ON DELETE CASCADE,
                title VARCHAR(50) NOT NULL,
                description TEXT,
                status BOOLEAN NOT NULL DEFAULT FALSE,
                deadline TIMESTAMPTZ NOT NULL,
                created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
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
            ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
            ADD COLUMN IF NOT EXISTS removed_at TIMESTAMPTZ,
            ADD COLUMN IF NOT EXISTS parent_id INTEGER REFERENCES "tasks" (id) ON DELETE CASCADE
            """
        )
        # CREATE TABLE IF NOT EXISTS skips existing tables, so replace the foreign key on
        # databases created before it cascaded. Safe to run every start.
        self.conn.execute('ALTER TABLE "tasks" DROP CONSTRAINT IF EXISTS tasks_gid_fkey')
        self.conn.execute(
            """
            ALTER TABLE "tasks" ADD CONSTRAINT tasks_gid_fkey
                FOREIGN KEY (gid) REFERENCES "goals" (id) ON DELETE CASCADE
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
                title TEXT,
                creation_time TIMESTAMPTZ NOT NULL,
                completion_time TIMESTAMPTZ NOT NULL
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
        # Same for title, which stays nullable: it is lost for tasks purged before this existed.
        self.conn.execute('ALTER TABLE "task_logs" ADD COLUMN IF NOT EXISTS title TEXT')
        self.conn.execute(
            """
            UPDATE "task_logs" tl SET title = t.title
            FROM "tasks" t
            WHERE t.id = tl.tid AND tl.title IS NULL
            """
        )

    def inbox(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS  "inbox" (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                uid INTEGER NOT NULL REFERENCES "users" (id),
                gid INTEGER NOT NULL REFERENCES "goals" (id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                description TEXT,
                deadline TIMESTAMPTZ NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
                read TIMESTAMPTZ
            )
            """
        )
        # CREATE TABLE IF NOT EXISTS skips existing tables, so add the foreign key to
        # databases created before uid referenced users. Safe to run every start.
        self.conn.execute('ALTER TABLE "inbox" DROP CONSTRAINT IF EXISTS inbox_uid_fkey')
        self.conn.execute(
            """
            ALTER TABLE "inbox" ADD CONSTRAINT inbox_uid_fkey
                FOREIGN KEY (uid) REFERENCES "users" (id)
            """
        )
        # Same for gid. Messages whose goal is already gone can't be accepted and would
        # block the foreign key, so remove them first, as the cascade would have.
        self.conn.execute(
            """
            DELETE FROM "inbox" i
            WHERE NOT EXISTS (SELECT 1 FROM "goals" g WHERE g.id = i.gid)
            """
        )
        self.conn.execute('ALTER TABLE "inbox" DROP CONSTRAINT IF EXISTS inbox_gid_fkey')
        self.conn.execute(
            """
            ALTER TABLE "inbox" ADD CONSTRAINT inbox_gid_fkey
                FOREIGN KEY (gid) REFERENCES "goals" (id) ON DELETE CASCADE
            """
        )
        # Same for read (when the message was read; NULL means unread).
        self.conn.execute('ALTER TABLE "inbox" ADD COLUMN IF NOT EXISTS read TIMESTAMPTZ')

    def use_timestamptz(self):
        # Databases created before TIMESTAMPTZ was used have plain TIMESTAMP columns
        # holding UTC values. Convert them; already converted columns are skipped.
        self.conn.execute(
            """
            DO $$
            DECLARE c record;
            BEGIN
                FOR c IN
                    SELECT table_name, column_name FROM information_schema.columns
                    WHERE table_schema = 'public'
                      AND table_name IN ('users', 'goals', 'tasks', 'task_logs')
                      AND data_type = 'timestamp without time zone'
                LOOP
                    EXECUTE format(
                        'ALTER TABLE %I ALTER COLUMN %I TYPE TIMESTAMPTZ USING %I AT TIME ZONE ''UTC''',
                        c.table_name, c.column_name, c.column_name
                    );
                END LOOP;
            END $$
            """
        )

    def indexes(self):
        # Postgres only indexes primary keys and unique columns by itself. These cover
        # the lookups by owner, the purge of removed tasks, the date ranges of logs
        # and the count of each goal's logs.
        self.conn.execute('CREATE INDEX IF NOT EXISTS goals_uid_idx ON "goals" (uid)')
        self.conn.execute('CREATE INDEX IF NOT EXISTS tasks_gid_idx ON "tasks" (gid)')
        self.conn.execute('CREATE INDEX IF NOT EXISTS tasks_parent_id_idx ON "tasks" (parent_id)')
        self.conn.execute('CREATE INDEX IF NOT EXISTS tasks_removed_at_idx ON "tasks" (removed_at) WHERE removed_at IS NOT NULL')
        self.conn.execute('CREATE INDEX IF NOT EXISTS inbox_uid_idx ON "inbox" (uid)')
        self.conn.execute('CREATE INDEX IF NOT EXISTS task_logs_uid_completion_time_idx ON "task_logs" (uid, completion_time)')
        self.conn.execute('CREATE INDEX IF NOT EXISTS task_logs_tid_idx ON "task_logs" (tid)')
        self.conn.execute('CREATE INDEX IF NOT EXISTS task_logs_gid_idx ON "task_logs" (gid)')
