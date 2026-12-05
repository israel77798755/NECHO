
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User, Student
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


# Protected and personalized AI chat endpoint
@router.post(
    "/chat",
    response_model=ChatResponse
)
def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversation_id = (
        request.conversation_id or uuid4()
    )

    thread_id = (
        f"user_{current_user.id}_conversation_{conversation_id}"
    )

    # Find the logged-in user's student profile
    statement = select(Student).where(
        Student.user_id == current_user.id
    )

    student = db.execute(
        statement
    ).scalar_one_or_none()

    # Prepare personalized student information
    student_context = None

    if student is not None:
        career_goals = [
            goal.career_goal
            for goal in student.career_goals
        ]

        student_context = (
            f"Name: {student.name}\n"
            f"Department: {student.department}\n"
            f"Academic year: {student.year}\n"
            f"Age: {student.age}\n"
            f"Career goals: "
            f"{', '.join(career_goals) if career_goals else 'Not specified'}"
        )

    # Generate the AI response
    reply = get_ai_response(
        message=request.message,
        conversation_id=thread_id,
        student_context=student_context
    )

    return ChatResponse(
        conversation_id=conversation_id,
        reply=reply
    )
