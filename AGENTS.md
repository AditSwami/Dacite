# Agent guidelines — Dacite

FastAPI + psycopg 3 (raw SQL, no ORM) + PostgreSQL 18, Python 3.14. The backend for Dacite-UI.
These rules are not optional. If a change can't follow them, stop and ask.

## The three layers

```
Route  ──calls──▶  Service  ──calls──▶  Repo  ──▶  Postgres
```

| Layer | File | Does | Never |
|---|---|---|---|
| **Route** | `<F>/Routes/Routes.py` | Declares the path and `response_model`, injects the service and `uid`, calls one service method and returns it. | SQL, decisions, catching errors. |
| **Service** | `<F>/Service/Service.py` | A class (`GoalsService`, `TaskService`, `LogService`, `InboxService`, `UserService`) holding the connection. Business rules, limits, transactions. Turns a `None`/`False` from a repo into an `AppException`. | SQL, HTTP objects. |
| **Repo** | `<F>/Repo/Repo.py` | Plain functions, connection first, one job (normally one query) each. Returns a model, list, count, `None` or `bool`. | Business rules, commit. |

- A repo raises only one kind of error: an expected constraint violation, translated to an `AppException` with
  `raise ... from e` (e.g. `username_taken` in `Users/Repo/Repo.py`).
- A service may use another feature's service (`InboxService` → `TaskService` → `LogService`) or repo (`goals_repo`, `users_repo`).

## Where things go
```
app.py          the app, lifespan, exception handlers, purge loop, router registration
Schema.rb       plain SQL despite the extension; a readable copy of the schema, never executed
Core/
  Database/Connections/      BuildConnPool.py (pool), GetConn.py (dbCon)
  Database/Initialization/   InitializeTables.py
  Repo/                      queries that belong to no feature (the task purge)
  Service/Service.py         get_service, one get_<f>_service per feature (get_goal_service…), health check, purge
  Service/Exceptions/        AppException and its subclasses
  Service/Logging/           the error logger
  Service/Security/          Auth, PasswordHasher
  Service/TimeZone.py        UserTimeZone
Goals/ Tasks/ Logs/ Inbox/ Users/    each has Models.py (Inbox's is Model.py), Repo/, Service/, Routes/
```
- There are no `__init__.py` files. Search `Core/` before creating a helper.

## Naming
- PascalCase folders and files, `snake_case` functions. A table's key is `id`; references to it are
  `uid`, `gid`, `tid`.
- Models are `<X>Base`, `<X>Create`, `<X>Update`, `<X>Public`; plain `<X>` is a full row.
- URLs are `/<feature>/<verb>`, not nested: `POST /goals/create`, `GET /goals/get/{goal_id}`, `PUT /goals/update`,
  `DELETE /goals/delete/{goal_id}`. Repo and service functions use the same verbs (`create_goal`, `get_goal`).
- Route aliases are short: `gse`, `tse`, `curr_uid`. A function's name says what it does or counts (`count_active_goals`).

## Models and validation
- Model fields match column names. Type hints on signatures.
- Shape and length limits go in the model with `Field`. Rules that need the clock, the database or meaning (blank title,
  deadline in the past, limits) go in the service and raise `ValidationException` or the fitting `AppException`.
- The blank-title check runs on create and update; the past-deadline check runs on create only, so overdue goals and
  tasks stay editable.
- Pass a request model through as one object, not loose fields (`get_user(user: UserLogin)`).
- `<X>Update`: `None` means leave unchanged, and the SQL uses `COALESCE`.
- `response_model` must not expose passwords or `uid`: use a Public model.
- Incoming datetimes are `AwareDatetime`. They are stored as `TIMESTAMPTZ` and sessions run in UTC.
  Working out the user's day needs their zone: `UserTimeZone`.

## SQL and connections
- One pooled connection per request, through `dbCon`. `pool.connection()` commits after the request and rolls back if an
  exception escapes. That commit runs when the route function returns, before the response is sent.
  This is why `dbCon` uses `scope="function"`: a failed commit becomes an error response. Never call `commit` in a feature.
- Steps that must succeed together go in `with self.conn.transaction():`.
- Counting toward a per-user limit: call `users_repo.lock_user` first, inside that transaction.
- Values are always parameters (`%s` or `%(name)s`), never formatted into SQL. Only constants like `GOAL_COLUMNS` may be.
- Triple-quote any SQL longer than a line.
- Every query on user data filters by `uid`. Tasks have none, so join `goals`.
- Rows are dicts by default: read by name (`row["count"]`) and call `fetchone()` once. Use `class_row(Model)` to get
  models. `bool` results come from `cursor.rowcount > 0`.

## Schema
- `InitializeTables` runs on every server start, on databases that already hold data. There is no migration tool.
- New table: a new method, called in `__init__`. Changed table: also add an idempotent `ALTER`.
- Make every change in `Schema.rb` too, so the two match. Index the columns queries filter on, in `indexes()`.

## Errors and logging
- Every error body is `{"error": {"code", "message", "details"}}`.
- Use the `AppException` subclasses in `Core/Service/Exceptions/Exceptions.py`. Reuse one and pass `code=` when the app
  must tell the case apart. Codes are a contract with Dacite-UI: list new or changed ones in the PR.
- A reached limit returns 429 (`TaskLimitExceededException`).
- Never raise `HTTPException`. Never catch broad exceptions to hide them.
- Expected client errors are listed in `HANDLED_EXCEPTIONS` and not logged. Add a new such class there.
- `app.py`'s handlers log everything else as JSON lines to `logs/errors.log` through `get_logger()`.
- Don't log secrets. No `print`.

## Auth
- `uid` comes only from the token, through `get_current_user` (`get_refresh_user` only for renewing tokens). Never from
  the body or path.
- Routers set `dependencies=[Depends(get_current_user)]`. Users splits into `public` and `private` routers.
- Access tokens last 1 hour, refresh tokens 30 days; a `type` claim tells them apart.
- Secrets go in a request body or header, never the URL. Hash passwords with `ph`.
- Someone else's row is a 404, not a 403.

## Configuration
- Tunable limits are `UPPER_CASE` module constants, read with `os.getenv` and a default, in the service that owns them
  (`ACTIVE_GOAL_LIMIT`, `MESSAGE_LIMIT`; `PURGE_INTERVAL_SECONDS` is in `app.py`).
- Required: `DB_URL`, `PUBLIC_KEY`. Optional: `ALGORITHM`. `.env.development` is git-ignored: never print or commit it.

## Adding a feature
1. `Schema.rb` and `Core/Database/Initialization/InitializeTables.py`
2. `<F>/Models.py`
3. `<F>/Repo/Repo.py`
4. `<F>/Service/Service.py`
5. `Core/Service/Service.py`: add `get_<f>_service` and a case in `get_service`
6. `<F>/Routes/Routes.py`
7. `include_router` in `app.py`
8. Test over HTTP

Adding to an existing feature uses only the steps it needs. A new column still needs step 1.

## Not settled
Match the file you're in. Don't rename or "clean up" these; ask.
- `getall` vs `getAll` in URLs; `Model.py` vs `Models.py`.
- `conn` vs `db_connection`; upper vs lower case SQL keywords (Logs uses lower).

## How agents work here
- Opus plans, orchestrates and reviews, and never writes code. Codex agents do all subagent work: writing code,
  searching, running tests and builds, filing issues. Keep Claude token use low.
- Agents write the service logic themselves (no `TODO(Adit)` stubs), keep edits as small as possible, and tell Adit
  what they did and how.
- One thread works on one of: backend, UI (`Dacite-UI`), MCP (`Dacite-MCP`). Never mix; report what the others need.
- Each feature or bug gets its own branch (`feat/`, `fix/`, `perf/`, `docs/`). Test it end to end, then open a PR
  against `main` for Adit to review. Agents don't merge.
- The PR description lists every file touched with a few words (keep it current on later pushes), how it was tested,
  and the terminology.
- Simple bugs: fix them in a PR labelled `bug`. Complex bugs, or ones needing Adit's decision: a GitHub issue with a
  suggestion. Feature ideas: mention them, don't build them.
- Explain each step, what things are named and why, and teach the terms so Adit can write better prompts.
- Build for scale and redundancy, and keep features easy to add.
- Unsure whether something is a preference or an accident? Ask.

## Running
```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
docker compose up -d              # Postgres on localhost:5431
# create .env.development with DB_URL and PUBLIC_KEY
.venv/bin/fastapi dev app.py      # port 8000, docs at /docs
```
**Starting the server alters the database in `DB_URL`.** `compose.yaml` has no named volume, so never
`docker compose down` Adit's database. Test against a throwaway one
(variables set in the shell win over `.env.development`):
```
docker run -d --rm --name dacite-test -e POSTGRES_PASSWORD=test -p 5499:5432 postgres:18
DB_URL=postgresql://postgres:test@localhost:5499/postgres PUBLIC_KEY=$(openssl rand -hex 32) .venv/bin/fastapi dev app.py --port 8010
docker stop dacite-test           # when done
```
There is no automated test suite. Test over HTTP (`curl`): the success case, each error, and a second user who must not
see the first user's data.
