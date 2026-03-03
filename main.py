from fastapi import FastAPI
import os

app = FastAPI()

@app.get("/")
def root():
    return {"message": "API is live"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/env")
def get_env():
    return {"env": os.getenv("APP_ENV", "not set")}
