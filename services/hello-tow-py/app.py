from fastapi import FastAPI
import os

app = FastAPI(title="TowDispatch - Hello Tow Service")

@app.get("/")
def read_root():
    return {
        "service": "hello-tow-py",
        "message": "Hello Tow Company! Dispatch systems online.",
        "version": os.getenv("APP_VERSION", "dev")
    }

@app.get("/health")
def health_check():
    return {"status": "ok"}

