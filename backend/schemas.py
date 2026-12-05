from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
class UserLogin(BaseModel):
    email: EmailStr
    password: str
class TokenResponse(BaseModel):
    access_token: str
    token_type: str

class RoadmapStage(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    description: str = Field(min_length=10, max_length=1000)
    topics: list[str] = Field(min_length=1)
    projects: list[str] = Field(min_length=1)
    estimated_duration: str = Field(min_length=2, max_length=50)


class CareerRoadmapResponse(BaseModel):
    career_goal: str
    current_level: str
    total_duration: str
    stages: list[RoadmapStage] = Field(min_length=1)
