from importlib.resources import path
import time
from typing import Annotated

from fastapi import FastAPI, Request, HTTPException, status
import secrets
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from src.api.router import api_router
from src.core.config import Config

app = FastAPI()
security = HTTPBasic()
config = Config()
@app.middleware("http")
async def log_request_time(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    print(f"Request: {request.url} completed in {process_time:.4f} seconds")
    return response

@app.middleware("http")
async def log_header_request(request: Request, call_next):
    print(f"Request headers: {request.headers}")
    response = await call_next(request)
    return response

@app.middleware("http")
async def authenticate_request(request: Request, call_next):    
    try:
        credentials = await security(request)
    except HTTPException as ex:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"detail": ex.detail},
            headers=ex.headers
        )

    valid_username = secrets.compare_digest(credentials.username, config.USERNAME)
    valid_password = secrets.compare_digest(credentials.password, config.PASSWORD)
    if not (valid_username and valid_password):
        return JSONResponse(
            status_code=401,
            content={"detail": "Invalid credentials"},
            headers={"WWW-Authenticate": "Basic"},
        )

    return await call_next(request)
    

app.include_router(api_router)
