
from uuid import UUID, uuid4

from fastapi import APIRouter
from pydantic import BaseModel, Field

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


# AI chat endpoint
@router.post(
    "/chat",
    response_model=ChatResponse
)
def chat(request: ChatRequest):

    conversation_id = (
        request.conversation_id or uuid4()
    )

    reply = get_ai_response(
        message=request.message,
        conversation_id=str(conversation_id)
    )

    return ChatResponse(
        conversation_id=conversation_id,
        reply=reply
    )
