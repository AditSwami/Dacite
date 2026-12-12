from fastapi import FastAPI
from contextlib import asynccontextmanager

from fastapi.responses import JSONResponse

from Core.Database.Connections.GetConn import dbCon
from Core.Database.Connections.BuildConnPool import pool
from Core.Database.Initialization.InitializeTables import InitializeTables
from Core.Service.Exceptions.Exceptions import AppException, handle_app_exception
from Core.Service.Service import health_check as hc
from Users.Routes.Routes import route as user_router
from Goals.Routes.Routes import router as goals_router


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
def read_root():
    return {"message": "Hello, World!"}

@app.get("/health")
def health_check(conn: dbCon):
    return hc(conn)

app.include_router(user_router)
app.include_router(goals_router)

