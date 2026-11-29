
from fastapi import FastAPI
from backend.routers.students import router as students_router
from backend.routers.chat import router as chat_router


# Create the NECHO API application
app = FastAPI(
    title="NECHO API",
    description="AI-powered technology career guidance platform",
    version="0.1.0"
)


# Connect routers
app.include_router(students_router)
app.include_router(chat_router)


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
