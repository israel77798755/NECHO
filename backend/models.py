from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"),
        unique=True,
        nullable=True
    )

    user: Mapped["User | None"] = relationship(
        back_populates="student"
    )


    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    email: Mapped[str | None] = mapped_column(
        String(254),
        nullable=True,
    )

    department: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    year: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    age: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    career_goals: Mapped[list["CareerGoal"]] = relationship(
    back_populates="student",
    cascade="all, delete-orphan"
)
    github_url: Mapped[str | None] = mapped_column(
    String(255),
    nullable=True
)
class CareerGoal(Base):
    __tablename__ = "career_goals"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    career_goal: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id"),
        nullable=False
    )

    student: Mapped["Student"] = relationship(
        back_populates="career_goals"
    )
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    email: Mapped[str] = mapped_column(
        String(254),
        unique=True,
        index=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False
    )
    role: Mapped[str] = mapped_column(
    String(20),
    default="student",
    nullable=False
)
    
    student: Mapped["Student | None"] = relationship(
        back_populates="user",
        uselist=False
    )
