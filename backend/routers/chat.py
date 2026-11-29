
from fastapi import APIRouter
from pydantic import BaseModel


# Create the chat router
router = APIRouter(
    prefix="/api",
    tags=["Chat"]
)


# Request model
class ChatRequest(BaseModel):
    message: str


# Chat endpoint
@router.post("/chat")
async def chat(request: ChatRequest):
    return {
        "message_received": request.message,
        "reply": "NECHO received your message successfully!"
    }
