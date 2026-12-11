from fastapi import FastAPI
from contextlib import asynccontextmanager

from Core.Database.Connections.GetConn import dbCon
from Core.Database.Connections.BuildConnPool import pool
from Core.Service.Service import health_check as hc

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code
    pool.open()
    yield
    # Shutdown code
    pool.close()
        
app = FastAPI(lifespan=lifespan)

@app.get("/")
def read_root():
    return {"message": "Hello, World!"}

@app.get("/health")
def health_check(conn: dbCon):
    return hc(conn)

