from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import time
import os
import logging
from collections import defaultdict

app = FastAPI(title="Production Ready FastAPI Demo")

# ----------------------
# Logging Setup
# ----------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("app")

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(
        f"{request.method} {request.url.path} "
        f"Status: {response.status_code} "
        f"Time: {process_time:.4f}s"
    )
    return response

# ----------------------
# Response Models
# ----------------------
class HealthResponse(BaseModel):
    status: str

class EnvResponse(BaseModel):
    env: str

# ----------------------
# Global Error Handler
# ----------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal Server Error"}
    )

# ----------------------
# Rate Limiting (Simple)
# ----------------------
request_counts = defaultdict(int)
RATE_LIMIT = 20  # requests per minute

@app.middleware("http")
async def rate_limiter(request: Request, call_next):
    client_ip = request.client.host
    request_counts[client_ip] += 1
    if request_counts[client_ip] > RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    response = await call_next(request)
    return response

# ----------------------
# Endpoints
# ----------------------

@app.get("/", response_model=dict)
def root():
    return {"message": "API is live"}

@app.get("/health", response_model=HealthResponse)
def health():
    return {"status": "healthy"}

@app.get("/env", response_model=EnvResponse)
def get_env():
    return {"env": os.getenv("APP_ENV", "Production")}

# ----------------------
# Simple Token Auth
# ----------------------

API_TOKEN = os.getenv("API_TOKEN", "secret123")

def verify_token(token: str):
    if token != API_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.get("/secure")
def secure_endpoint(token: str = Depends(verify_token)):
    return {"message": "Authorized access"}

