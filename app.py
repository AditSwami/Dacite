from typing import Annotated

from fastapi import FastAPI, Request
from contextlib import asynccontextmanager

from fastapi.responses import JSONResponse

from Core.Database.Connections.GetConn import dbCon
from Core.Database.Connections.BuildConnPool import pool
from Core.Database.Initialization.InitializeTables import InitializeTables
from Core.Service.Exceptions.Exceptions import AppException, UnauthorizedException, handle_app_exception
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

@app.exception_handler(AppException)
async def app_exception_handler(request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content=handle_app_exception(exc),
    )

@app.get("/")
def health_check(conn: dbCon):
    return hc(conn)

app.include_router(public_user_router)
app.include_router(private_user_router)
app.include_router(goals_router)
app.include_router(logs_router)
app.include_router(tasks_router)

