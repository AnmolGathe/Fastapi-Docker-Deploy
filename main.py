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
def env():
    return {"env_variable": os.getenv("MY_ENV", "Not Set")}
