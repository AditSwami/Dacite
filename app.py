from typing import Annotated

from fastapi import FastAPI, Request
from contextlib import asynccontextmanager

from fastapi.responses import JSONResponse

from Core.Database.Connections.GetConn import dbCon
from Core.Database.Connections.BuildConnPool import pool
from Core.Database.Initialization.InitializeTables import InitializeTables
from Core.Service.Exceptions.Exceptions import AppException, UnauthorizedException, handle_app_exception, should_log
from Core.Service.Logging.Logger import get_logger
from Core.Service.Service import health_check as hc
from Users.Routes.Routes import public as public_user_router, private as private_user_router
from Goals.Routes.Routes import route as goals_router
from Logs.Routes.Routes import route as logs_router
from Tasks.Routes.Routes import route as tasks_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code
    pool.open()
    with pool.connection() as conn:
        InitializeTables(conn=conn)
    yield
    # Shutdown code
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

