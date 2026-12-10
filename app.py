from fastapi import FastAPI
from Core.Service.Service import health_check as hc

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello, World!"}

@app.get("/health")
def health_check():
    return hc()

