
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import User, Student
from backend.security import get_current_user
from backend.services.ai_chat import generate_career_roadmap
from backend.schemas import CareerRoadmapResponse

# Create the roadmap router
router = APIRouter(
    prefix="/api",
    tags=["Career Roadmap"]
)
# Roadmap request model
class RoadmapRequest(BaseModel):
    career_goal: str = Field(
        min_length=2,
        max_length=100
    )

    current_level: str = Field(
        min_length=2,
        max_length=50
    )



@router.post(
    "/roadmap",
    response_model=CareerRoadmapResponse
)
def create_career_roadmap(
    request: RoadmapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Find the logged-in student's profile
    statement = select(Student).where(
        Student.user_id == current_user.id
    )

    student = db.execute(
        statement
    ).scalar_one_or_none()

    # Prepare student information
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
            f"Existing career goals: "
            f"{', '.join(career_goals) if career_goals else 'Not specified'}"
        )

    # Generate the roadmap using Gemini
    roadmap = generate_career_roadmap(
        career_goal=request.career_goal,
        current_level=request.current_level,
        student_context=student_context
    )

    return roadmap
