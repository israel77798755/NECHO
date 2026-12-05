import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from backend.routers.students import router as students_router
from backend.routers.chat import router as chat_router
from backend.routers import auth, uploads
from fastapi.middleware.cors import CORSMiddleware
import time
from backend.config import DEBUG, ALLOWED_ORIGINS
from backend.routers.roadmap import router as roadmap_router

# Load environment variables from .env
load_dotenv()

# Read the Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
# Create the NECHO API application
app = FastAPI(
    title="NECHO API",
    description="AI-powered technology career guidance platform",
    version="0.1.0",
    debug=DEBUG
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
@app.middleware("http")
async def add_process_time_header(
    request: Request,
    call_next
):
    start_time = time.perf_counter()

    response = await call_next(request)

    process_time = time.perf_counter() - start_time

    response.headers["X-Process-Time"] = str(
        round(process_time, 4)
    )

    return response
# Handle expected HTTP errors
@app.exception_handler(HTTPException)
async def http_exception_handler(
    request: Request,
    exc: HTTPException
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code
        },
        headers=exc.headers
    )


# Handle unexpected server errors
@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception
):
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "status_code": 500
        }
    )

# Connect routers
app.include_router(students_router)
app.include_router(chat_router)
app.include_router(auth.router)
app.include_router(uploads.router)
app.include_router(roadmap_router)

# ==============================
# ROOT AND HEALTH ENDPOINTS
# ==============================

@app.get("/")
async def root():
    return {
        "message": "Welcome to NECHO API!",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy"
    }