import time

from fastapi import FastAPI, Request
from src.api.router import api_router

app = FastAPI()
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

app.include_router(api_router)
