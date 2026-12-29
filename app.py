import os
import asyncio

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from contextlib import asynccontextmanager

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import psycopg

from Core.Database.Connections.GetConn import dbCon
from Core.Database.Connections.BuildConnPool import pool
from Core.Database.Initialization.InitializeTables import InitializeTables
from Core.Service.Exceptions.Exceptions import AppException, ValidationException, format_errors, from_db_error, handle_app_exception, should_log
from Core.Service.Logging.Logger import get_logger
from Core.Service.Service import health_check as hc, purge_old_tasks
from Users.Routes.Routes import public as public_user_router, private as private_user_router
from Goals.Routes.Routes import route as goals_router
from Logs.Routes.Routes import route as logs_router
from Tasks.Routes.Routes import route as tasks_router
from Inbox.Routes.Routes import route as inbox_router

load_dotenv()

PURGE_INTERVAL_SECONDS = float(os.getenv("PURGE_INTERVAL_SECONDS", 60))

def purge_removed_tasks() -> None:
    with pool.connection() as conn:
        purge_old_tasks(conn)


async def purge_loop() -> None:
    """Every minute, delete tasks whose undo window has passed. One loop per server process."""
    while True:
        try:
            # The query blocks, so run it on a worker thread, not the event loop.
            await asyncio.to_thread(purge_removed_tasks)
        except Exception:
            logger.exception("Task purge failed")
        await asyncio.sleep(PURGE_INTERVAL_SECONDS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code
    pool.open()
    with pool.connection() as conn:
        InitializeTables(conn=conn)
    purger = asyncio.create_task(purge_loop())
    try:
        yield
    finally:
        # Shutdown code
        purger.cancel()
        await asyncio.gather(purger, return_exceptions=True)
        pool.close()

app = FastAPI(lifespan=lifespan)

logger = get_logger()


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    if should_log(exc):
        # The cause (e.g. the database error behind it) carries the useful traceback.
        cause = exc.__cause__ or exc
        logger.error(
            "%s %s -> %s: %s",
            request.method, request.url.path, exc.code, exc.message,
            exc_info=(type(cause), cause, cause.__traceback__),
            extra={
                "code": exc.code,
                "status_code": exc.status_code,
                "method": request.method,
                "path": request.url.path,
            },
        )
    return JSONResponse(
        status_code=exc.status_code,
        content=handle_app_exception(exc),
    )


@app.exception_handler(RequestValidationError)
async def request_validation_handler(request: Request, exc: RequestValidationError):
    # Same error shape as AppException instead of FastAPI's {"detail": [...]}.
    error = ValidationException(details=format_errors(exc.errors()))
    return JSONResponse(
        status_code=error.status_code,
        content=handle_app_exception(error),
    )


@app.exception_handler(psycopg.Error)
async def database_exception_handler(request: Request, exc: psycopg.Error):
    # Services turn the database errors they expect into AppExceptions. Any other
    # one ends up here and is always logged, because a check was missed or the
    # database is down.
    error = from_db_error(exc)
    logger.error(
        "%s %s -> %s: %s",
        request.method, request.url.path, type(exc).__name__, exc,
        exc_info=(type(exc), exc, exc.__traceback__),
        extra={
            "code": error.code,
            "status_code": error.status_code,
            "method": request.method,
            "path": request.url.path,
        },
    )
    return JSONResponse(
        status_code=error.status_code,
        content=handle_app_exception(error),
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    # Anything that was not raised as an AppException is a bug: log it and
    # answer with the same error shape as AppException.
    wrapped = AppException()
    logger.error(
        "%s %s -> unhandled %s: %s",
        request.method, request.url.path, type(exc).__name__, exc,
        exc_info=(type(exc), exc, exc.__traceback__),
        extra={
            "code": wrapped.code,
            "status_code": wrapped.status_code,
            "method": request.method,
            "path": request.url.path,
        },
    )
    return JSONResponse(
        status_code=wrapped.status_code,
        content=handle_app_exception(wrapped),
    )

@app.get("/")
def health_check(conn: dbCon):
    return hc(conn)

app.include_router(public_user_router)
app.include_router(private_user_router)
app.include_router(goals_router)
app.include_router(logs_router)
app.include_router(tasks_router)
app.include_router(inbox_router)
