
from fastapi import APIRouter, Depends, status, HTTPException
from pydantic import (
    BaseModel,
    Field,
    EmailStr,
    field_validator,
    ConfigDict,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Student, CareerGoal, User
from backend.security import get_current_user

# ==============================
# CREATE THE STUDENT ROUTER
# ==============================

router = APIRouter(
    prefix="/students",
    tags=["Students"]
)


# ==============================
# PYDANTIC MODELS
# ==============================

class CareerGoalRequest(BaseModel):
    career_goal: str = Field(min_length=2, max_length=150)


class CareerGoalResponse(BaseModel):
    id: int
    student_id: int
    career_goal: str
    message: str


class StudentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: EmailStr
    department: str = Field(min_length=2, max_length=100)
    current_year: int = Field(ge=1, le=6)
    age: int = Field(ge=16, le=100)

    @field_validator("name", "department")
    @classmethod
    def validate_text_fields(cls, value):
        value = value.strip()

        if not value:
            raise ValueError(
                "This field cannot be empty or contain only spaces"
            )

        return value


class StudentProfileCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    department: str = Field(min_length=2, max_length=100)
    current_year: int = Field(ge=1, le=6)
    age: int = Field(ge=16, le=100)

    @field_validator("name", "department")
    @classmethod
    def validate_text_fields(cls, value):
        value = value.strip()

        if not value:
            raise ValueError(
                "This field cannot be empty or contain only spaces"
            )

        return value

class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr | None
    department: str | None
    current_year: int | None = Field(
        default=None,
        validation_alias="year"
    )
    age: int | None


class StudentCreateResponse(BaseModel):
    message: str
    student: StudentResponse


class StudentUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: EmailStr
    department: str = Field(min_length=2, max_length=100)
    current_year: int = Field(ge=1, le=6)
    age: int = Field(ge=16, le=100)

    @field_validator("name", "department")
    @classmethod
    def validate_text_fields(cls, value):
        value = value.strip()

        if not value:
            raise ValueError(
                "This field cannot be empty or contain only spaces"
            )

        return value


class StudentUpdateResponse(BaseModel):
    message: str
    student_id: int
    updated_student: StudentResponse

class StudentPartialUpdateResponse(BaseModel):
    message: str
    student_id: int
    updated_student: StudentResponse

class StudentDeleteResponse(BaseModel):
    message: str
    student_id: int

class StudentPartialUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=50)
    email: EmailStr | None = None
    department: str | None = Field(default=None, min_length=2, max_length=100)
    current_year: int | None = Field(default=None, ge=1, le=6)
    age: int | None = Field(default=None, ge=16, le=100)

    @field_validator("name", "department")
    @classmethod
    def validate_text_fields(cls, value):
        if value is None:
            return value

        value = value.strip()

        if not value:
            raise ValueError(
                "This field cannot be empty or contain only spaces"
            )

        return value


# ==============================
# DEPENDENCY
# ==============================

def get_student_filters(
    department: str = "all",
    year: int = 1
):
    return {
        "department": department,
        "year": year
    }


# ==============================
# STUDENT ENDPOINTS
# ==============================

# GET ALL STUDENTS

@router.get("", response_model=list[StudentResponse])
def get_students(
    db: Session = Depends(get_db)
):
    statement = select(Student)
    students = db.execute(statement).scalars().all()

    return students


# CREATE PROFILE FOR THE LOGGED-IN USER

@router.post(
    "/me",
    status_code=status.HTTP_201_CREATED,
    response_model=StudentCreateResponse
)
def create_my_student_profile(
    student: StudentProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    statement = select(Student).where(
        Student.user_id == current_user.id
    )

    existing_student = db.execute(
        statement
    ).scalar_one_or_none()

    if existing_student is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Student profile already exists"
        )

    new_student = Student(
        user_id=current_user.id,
        name=student.name,
        email=current_user.email,
        department=student.department,
        year=student.current_year,
        age=student.age
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {
        "message": "Student profile created successfully",
        "student": new_student
    }


# GET PROFILE FOR THE LOGGED-IN USER

@router.get(
    "/me",
    response_model=StudentResponse
)
def get_my_student_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    statement = select(Student).where(
        Student.user_id == current_user.id
    )

    student = db.execute(
        statement
    ).scalar_one_or_none()

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student profile not found"
        )

    return student

# CREATE A STUDENT

@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=StudentCreateResponse
)
def create_student(
    student: StudentCreate,
    db: Session = Depends(get_db)
):
    new_student = Student(
        name=student.name,
        email=str(student.email),
        department=student.department,
        year=student.current_year,
        age=student.age
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {
        "message": "Student created successfully",
        "student": new_student
    }


# UPDATE A STUDENT COMPLETELY

@router.put(
    "/{student_id}",
    response_model=StudentUpdateResponse
)
def update_student(
    student_id: int,
    student: StudentUpdate,
    db: Session = Depends(get_db)
):
    statement = select(Student).where(Student.id == student_id)

    existing_student = db.execute(statement).scalar_one_or_none()

    if existing_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    existing_student.name = student.name
    existing_student.email = str(student.email)
    existing_student.department = student.department
    existing_student.year = student.current_year
    existing_student.age = student.age

    db.commit()
    db.refresh(existing_student)

    return {
        "message": "Student updated successfully",
        "student_id": existing_student.id,
        "updated_student": existing_student
    }


# PARTIALLY UPDATE A STUDENT

@router.patch(
    "/{student_id}",
    response_model=StudentPartialUpdateResponse
)
def partial_update_student(
    student_id: int,
    student: StudentPartialUpdate,
    db: Session = Depends(get_db)
):
    statement = select(Student).where(Student.id == student_id)

    existing_student = db.execute(statement).scalar_one_or_none()

    if existing_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    updates = student.model_dump(exclude_unset=True)

    if "name" in updates and updates["name"] is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Student name cannot be null"
        )

    if "name" in updates:
        existing_student.name = updates["name"]

    if "email" in updates:
        email = updates["email"]
        existing_student.email = str(email) if email is not None else None

    if "department" in updates:
        existing_student.department = updates["department"]

    if "current_year" in updates:
        existing_student.year = updates["current_year"]

    if "age" in updates:
        existing_student.age = updates["age"]

    db.commit()
    db.refresh(existing_student)

    return {
        "message": "Student partially updated successfully",
        "student_id": existing_student.id,
        "updated_student": {
            "id": existing_student.id,
            "name": existing_student.name,
            "email": existing_student.email,
            "department": existing_student.department,
            "current_year": existing_student.year,
            "age": existing_student.age
        }
    }


# DELETE A STUDENT

@router.delete(
    "/{student_id}",
    response_model=StudentDeleteResponse
)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    statement = select(Student).where(Student.id == student_id)

    existing_student = db.execute(statement).scalar_one_or_none()

    if existing_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    db.delete(existing_student)
    db.commit()

    return {
        "message": "Student deleted successfully",
        "student_id": student_id
    }


# GET ONE STUDENT

@router.get("/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    if student_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student ID must be greater than zero"
        )

    statement = select(Student).where(Student.id == student_id)

    student = db.execute(statement).scalar_one_or_none()

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    return student


# SAVE A CAREER GOAL

@router.post(
    "/{student_id}/career-goal",
    response_model=CareerGoalResponse,
    status_code=status.HTTP_201_CREATED
)
def save_career_goal(
    student_id: int,
    request: CareerGoalRequest,
    db: Session = Depends(get_db)
):
    statement = select(Student).where(Student.id == student_id)

    existing_student = db.execute(statement).scalar_one_or_none()

    if existing_student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    new_goal = CareerGoal(
        career_goal=request.career_goal,
        student=existing_student
    )

    db.add(new_goal)
    db.commit()
    db.refresh(new_goal)

    return {
        "id": new_goal.id,
        "student_id": new_goal.student_id,
        "career_goal": new_goal.career_goal,
        "message": "Career goal saved successfully"
    }


# GET STUDENT COURSE

@router.get("/{student_id}/courses/{course_id}")
async def get_student_course(
    student_id: int,
    course_id: int
):
    return {
        "student_id": student_id,
        "course_id": course_id,
        "message": "Student course information retrieved successfully"
    }


# GET COURSE PROGRESS

@router.get("/{student_id}/courses/{course_id}/progress")
async def get_course_progress(
    student_id: int,
    course_id: int,
    include_progress: bool = True
):
    return {
        "student_id": student_id,
        "course_id": course_id,
        "include_progress": include_progress,
        "message": "Course progress retrieved successfully"
    }
