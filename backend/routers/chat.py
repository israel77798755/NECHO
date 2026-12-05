
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from backend.models import User
from backend.security import get_current_user
from backend.services.ai_chat import get_ai_response


# Create the chat router
router = APIRouter(
    prefix="/api",
    tags=["Chat"]
)


# Request model
class ChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=4000
    )

    conversation_id: UUID | None = None


# Response model
class ChatResponse(BaseModel):
    conversation_id: UUID
    reply: str


# Protected AI chat endpoint
@router.post(
    "/chat",
    response_model=ChatResponse
)
def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    conversation_id = (
        request.conversation_id or uuid4()
    )

    thread_id = (
        f"user_{current_user.id}_conversation_{conversation_id}"
    )

    reply = get_ai_response(
        message=request.message,
        conversation_id=thread_id
    )

    return ChatResponse(
        conversation_id=conversation_id,
        reply=reply
    )
