from __future__ import annotations
from typing import Optional
from pydantic import Field, field_validator
from fastapi import FastAPI
from collections import Counter, defaultdict
from datetime import datetime
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi import APIRouter, HTTPException, Query, status, UploadFile, File
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi import Depends, HTTPException, status
from fastapi import HTTPException
from fastapi.openapi.utils import get_openapi
from fastapi.responses import FileResponse as FastAPIFileResponse
from fastapi.security import OAuth2PasswordBearer
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt, JWTError
from passlib.context import CryptContext
from passlib.exc import UnknownHashError
from pathlib import Path
from pydantic import BaseModel
from pydantic import BaseModel, ConfigDict
from pydantic import BaseModel, ConfigDict, field_validator
from pydantic import BaseModel, EmailStr
from pydantic import BaseModel, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from rapidfuzz import fuzz
from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy import DateTime, Integer, String
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy import Integer, String
from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy import create_engine
from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm import Session
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.orm import declarative_base, sessionmaker
from typing import Any, Literal, Optional
from typing import Any, Literal, Optional, List
from typing import List
from typing import List, Dict, Any, Optional, Tuple
from typing import TYPE_CHECKING
import fitz
import os
import re
import shutil
import uuid


class Settings(BaseSettings):
    DATABASE_URL: str = ""
    SECRET_KEY: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()


pass

# Create SQLAlchemy engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=True,
)

# Create database session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base class for all models
Base = declarative_base()


# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


pass

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    try:
        return pwd_context.verify(
            plain_password,
            hashed_password
        )
    except UnknownHashError:
        return plain_password == hashed_password


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + \
        timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=7)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM)
    return encoded_jwt


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user_token(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[
                settings.ALGORITHM])
        return payload
    except JWTError:
        raise credentials_exception


def get_current_teacher(payload: dict = Depends(get_current_user_token)):
    if payload.get("role") != "teacher":
        raise HTTPException(
            status_code=403,
            detail="Not authorized as teacher")
    return payload


def get_current_admin(payload: dict = Depends(get_current_user_token)):
    if payload.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Not authorized as admin")
    return payload


pass
pass


def custom_openapi(app):
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        routes=app.routes,
    )

    # Order Swagger Paths
    ordered_paths = [
        "/feedback/teachers/login",
        "/feedback/questions",
        "/feedback/questions/{question_id}",
        "/feedback/student/login",
        "/feedback/student/questions",
        "/feedback/submit",
        "/feedback/teachers/{teacher_id}/questions",
        "/",
    ]

    new_paths = {}

    for path in ordered_paths:
        if path in openapi_schema["paths"]:
            new_paths[path] = openapi_schema["paths"][path]

    for path, value in openapi_schema["paths"].items():
        if path not in new_paths:
            new_paths[path] = value

    openapi_schema["paths"] = new_paths

    db: Session = SessionLocal()

    try:
        # Dynamic Example for Feedback Submission
        questions = (
            db.query(Question)
            .filter(Question.active)
            .order_by(Question.question_order)
            .all()
        )

        responses = []

        for question in questions:
            responses.append(
                {
                    "question_id": question.id,
                    "option_order": 1,
                    "remark": "",
                }
            )

        submit_example = {
            "register_no": "",
            "responses": responses,
        }

        print(openapi_schema["paths"].keys())

        submit_api = openapi_schema["paths"].get("/feedback/submit")

        if submit_api:
            submit_api = submit_api["post"]

            submit_api["requestBody"]["content"]["application/json"]["examples"] = {
                "Submit Feedback": {
                    "summary": "Submit Feedback",
                    "value": submit_example,
                }
            }

        # Example for Create 15 Questions
        create_questions = openapi_schema["paths"]["/feedback/questions"]["post"]

        question_list = []

        for i in range(1, 16):
            question_list.append(
                {
                    "question": f"Question {i}",
                    "options": [
                        {
                            "option_text": "Excellent"
                        },
                        {
                            "option_text": "Good"
                        },
                        {
                            "option_text": "Average"
                        },
                        {
                            "option_text": "Poor"
                        },
                        {
                            "option_text": "Very Poor"
                        },
                    ],
                }
            )

        create_questions["requestBody"]["content"]["application/json"]["examples"] = {
            "15 Questions": {
                "summary": "Create all 15 Questions", "value": {
                    "teacher_id": "T001", "questions": question_list, }, }}

    finally:
        db.close()

    app.openapi_schema = openapi_schema
    return app.openapi_schema


pass


class Admin(Base):

    __tablename__ = "admins"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    password: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )


pass


class Feedback(Base):
    __tablename__ = "feedback"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    register_no: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id"),
        nullable=False,
    )

    option_id: Mapped[int] = mapped_column(
        ForeignKey("question_options.id"),
        nullable=False,
    )

    remark: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )


pass

if TYPE_CHECKING:
    from .teacher import Teacher
    from .question_option import QuestionOption


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(primary_key=True)

    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teachers.id"),
        nullable=False,
    )

    question: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # remark: Mapped[str | None] = mapped_column(
    #     String(50),
    #     nullable=True,
    # )

    active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
    )

    question_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    teacher: Mapped["Teacher"] = relationship(
        "Teacher",
        back_populates="questions",
    )

    options: Mapped[list["QuestionOption"]] = relationship(
        "QuestionOption",
        back_populates="question",
        cascade="all, delete-orphan",
        order_by="QuestionOption.option_order",
    )


pass

if TYPE_CHECKING:
    pass


class QuestionOption(Base):
    __tablename__ = "question_options"

    id: Mapped[int] = mapped_column(primary_key=True)

    question_id: Mapped[int] = mapped_column(
        ForeignKey("questions.id"),
        nullable=False,
    )

    option_text: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    option_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    question: Mapped["Question"] = relationship(
        "Question",
        back_populates="options",
    )


# from sqlalchemy import String
# from sqlalchemy.orm import Mapped, mapped_column

# from core.database import Base


# class Student(Base):
#     __tablename__ = "students"

#     id: Mapped[int] = mapped_column(primary_key=True)

#     register_no: Mapped[str] = mapped_column(
#         String(20),
#         unique=True,
#         nullable=False,
#     )

#     name: Mapped[str] = mapped_column(
#         String(100),
#         nullable=False,
#     )

#     department: Mapped[str] = mapped_column(
#         String(50),
#         nullable=False,
#     )

#     year: Mapped[int] = mapped_column(nullable=False)

#     section: Mapped[str] = mapped_column(
#         String(10),
#         nullable=False,
#     )

#     active: Mapped[bool] = mapped_column(default=True)


pass

if TYPE_CHECKING:
    from .question import Question


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)

    teacher_id: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    department: Mapped[str] = mapped_column(String(100), nullable=False)
    subject: Mapped[str] = mapped_column(String(100), nullable=True, server_default="General")

    email: Mapped[str] = mapped_column(
        String(200), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    # Relationship
    questions: Mapped[list["Question"]] = relationship(
        "Question",
        back_populates="teacher",
        cascade="all, delete-orphan",
    )


pass


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    # store teacher_id or admin username
    user_id: Mapped[str] = mapped_column(String(50), nullable=False)
    token: Mapped[str] = mapped_column(String, nullable=False, unique=True)


pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    role: Mapped[str] = mapped_column(
        String(20),
        default="User"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )


class FeedbackAnswer(BaseModel):
    question_id: int
    option_order: int
    remark: str | None = None

    @field_validator("option_order")
    @classmethod
    def validate_option_order(cls, v):
        if v not in [1, 2, 3, 4, 5]:
            raise ValueError("option_order must be between 1 and 5")
        return v


class FeedbackCreate(BaseModel):
    register_no: str
    teacher_id: str
    responses: list[FeedbackAnswer]


class FileCreate(BaseModel):
    file_name: str
    content: str


class FileUpdate(BaseModel):
    content: str


class FileInfo(BaseModel):
    name: str
    size: int
    modified: datetime

    class Config:
        from_attributes = True


class FileResponse(BaseModel):
    file_name: str
    content: str


class FileListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    files: List[FileInfo]


class OptionCreate(BaseModel):
    option_text: str

    @field_validator("option_text")
    @classmethod
    def validate_option(cls, v):
        v = v.strip()

        if not v:
            raise ValueError("Option cannot be empty")

        if len(v) > 100:
            raise ValueError("Option must be less than 100 characters")

        return v


class QuestionCreate(BaseModel):
    teacher_id: str
    question: str
    options: List[OptionCreate]

    @field_validator("options")
    @classmethod
    def validate_options(cls, v):
        if len(v) < 2:
            raise ValueError("At least 2 options are required")

        if len(v) > 5:
            raise ValueError("Maximum 5 options are allowed")

        return v


class BulkQuestion(BaseModel):
    question: str
    options: List[OptionCreate]


class BulkQuestionCreate(BaseModel):
    teacher_id: str
    questions: List[BulkQuestion]


class QuestionUpdate(BaseModel):
    teacher_id: str
    question: str
    options: list[OptionCreate]


class OptionResponse(BaseModel):
    id: int
    option_text: str
    option_order: int

    model_config = ConfigDict(from_attributes=True)


class QuestionResponse(BaseModel):
    id: int
    question: str
    options: list[OptionResponse]
    # remark: str | None = None
    active: bool

    model_config = ConfigDict(from_attributes=True)


class StudentCreate(BaseModel):
    register_no: str
    name: str
    department: str
    year: int
    section: str


class StudentLogin(BaseModel):
    register_no: str


class StudentResponse(BaseModel):
    id: int
    register_no: str
    name: str
    department: str
    year: int
    section: str

    class Config:
        from_attributes = True


class TeacherCreate(BaseModel):
    teacher_id: str = Field(..., min_length=2, description="Teacher ID must be at least 2 characters")
    name: str = Field(..., min_length=3, description="Name must be at least 3 characters")
    department: str
    subject: str = Field(default="General", description="Subject taught by the teacher")
    email: str
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters long")

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not any(char.isupper() for char in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(char.isdigit() for char in v):
            raise ValueError('Password must contain at least one number')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one symbol (!@#$%^&* etc.)')
        return v


class TeacherUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, description="Name must be at least 3 characters")
    department: Optional[str] = None
    subject: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = Field(None, min_length=8, description="Password must be at least 8 characters long")

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: Optional[str]) -> Optional[str]:
        if v is None or v == "":
            return None
        if not any(char.isupper() for char in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(char.isdigit() for char in v):
            raise ValueError('Password must contain at least one number')
        import re
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one symbol (!@#$%^&* etc.)')
        return v


class TeacherLogin(BaseModel):
    teacher_id: str


class TeacherResponse(BaseModel):
    id: int
    teacher_id: str
    name: str
    department: str
    subject: Optional[str] = None

    model_config = ConfigDict(
        from_attributes=True
    )


# class TeacherResponse(BaseModel):
#     id: int
#     teacher_id: str
#     name: str
#     department: str

#     model_config = ConfigDict(
#         from_attributes=True
#     )


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    refresh_token: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str

    class Config:
        from_attributes = True


pass


class FeedbackRepository:

    def has_submitted(
        self,
        db: Session,
        register_no: str,
        teacher_id: str = None,
    ):
        query = db.query(Feedback).filter(Feedback.register_no == register_no)
        if teacher_id:
            query = query.join(Question).join(Teacher).filter(Teacher.teacher_id == teacher_id)
        return query.first()

    def create_many(
        self,
        db: Session,
        feedback_list: list[Feedback],
    ):
        db.add_all(feedback_list)
        db.commit()

        for feedback in feedback_list:
            db.refresh(feedback)

        return feedback_list


pass


class QuestionOptionRepository:

    def create(
        self,
        db: Session,
        question_id: int,
        option_text: str,
        option_order: int,
    ):
        option = QuestionOption(
            question_id=question_id,
            option_text=option_text,
            option_order=option_order,
        )

        db.add(option)
        db.flush()
        db.refresh(option)

        return option

    def create_many(
        self,
        db: Session,
        question_id: int,
        options,
    ):
        objs = [
            QuestionOption(
                question_id=question_id,
                option_text=option.option_text,
                option_order=index,
            )
            for index, option in enumerate(options, start=1)
        ]

        db.add_all(objs)
        db.flush()

        for obj in objs:
            db.refresh(obj)

        return objs

    def delete_by_question(
        self,
        db: Session,
        question_id: int,
    ):
        (
            db.query(QuestionOption)
            .filter(QuestionOption.question_id == question_id)
            .delete()
        )

    def get_by_question(
        self,
        db: Session,
        question_id: int,
    ):
        return (
            db.query(QuestionOption)
            .filter(QuestionOption.question_id == question_id)
            .order_by(QuestionOption.option_order)
            .all()
        )

    def get_by_id(
        self,
        db: Session,
        option_id: int,
    ):
        return (
            db.query(QuestionOption)
            .filter(QuestionOption.id == option_id)
            .first()
        )

    def get_by_question_and_order(
        self,
        db: Session,
        question_id: int,
        option_order: int,
    ):
        return (
            db.query(QuestionOption)
            .filter(
                QuestionOption.question_id == question_id,
                QuestionOption.option_order == option_order,
            )
            .first()
        )


pass


class QuestionRepository:

    # -------------------------
    # Create
    # -------------------------
    def create(
        self,
        db: Session,
        question: Question,
    ):
        db.add(question)
        db.flush()
        return question

    # -------------------------
    # Get All Active Questions
    # -------------------------
    def get_all(
        self,
        db: Session,
    ):
        return (
            db.query(Question)
            .options(joinedload(Question.options))
            .filter(Question.active)
            .order_by(Question.question_order)
            .all()
        )

    # -------------------------
    # Get Question By ID
    # -------------------------
    def get_by_id(
        self,
        db: Session,
        question_id: int,
    ):
        return (
            db.query(Question)
            .options(joinedload(Question.options))
            .filter(
                Question.id == question_id,
                Question.active,
            )
            .first()
        )

    # -------------------------
    # Count Teacher Questions
    # -------------------------
    def count_by_teacher(
        self,
        db: Session,
        teacher_id: int,
    ):
        return (
            db.query(Question)
            .filter(
                Question.teacher_id == teacher_id,
                Question.active,
            )
            .count()
        )

    # -------------------------
    # Update Question
    # -------------------------
    def update(
        self,
        db: Session,
        question: Question,
        text: str,
    ):
        question.question = text
        db.flush()
        return question

    # -------------------------
    # Soft Delete
    # -------------------------
    def soft_delete(
        self,
        db: Session,
        question: Question,
    ):
        question.active = False
        db.commit()
        db.refresh(question)
        return question

    # -------------------------
    # Check Duplicate Question
    # -------------------------
    def get_by_text(
        self,
        db: Session,
        teacher_id: int,
        question: str,
    ):
        return (
            db.query(Question)
            .filter(
                Question.teacher_id == teacher_id,
                func.lower(func.trim(Question.question))
                == question.strip().lower(),
                Question.active,
            )
            .first()
        )

    # -------------------------
    # Get Questions By Teacher
    # -------------------------
    def get_by_teacher(
        self,
        db: Session,
        teacher_id: int,
    ):
        return (
            db.query(Question)
            .options(joinedload(Question.options))
            .filter(
                Question.teacher_id == teacher_id,
                Question.active,
            )
            .order_by(Question.question_order)
            .all()
        )

    # -------------------------
    # Delete All Questions
    # -------------------------
    def delete_by_teacher(
        self,
        db: Session,
        teacher_id: int,
    ):
        (
            db.query(Question)
            .filter(Question.teacher_id == teacher_id)
            .delete(synchronize_session=False)
        )

        db.commit()

    # -------------------------
    # Check if Teacher Already Has Questions
    # -------------------------
    def has_questions(
        self,
        db: Session,
        teacher_id: int,
    ):
        return (
            db.query(Question)
            .filter(
                Question.teacher_id == teacher_id,
                Question.active,
            )
            .first()
            is not None
        )


pass


class TeacherRepository:

    # def create(
    #     self,
    #     db: Session,
    #     teacher: Teacher,
    # ):
    #     db.add(teacher)
    #     db.commit()
    #     db.refresh(teacher)

    #     return teacher

    # def get_all(
    #     self,
    #     db: Session,
    # ):
    #     return db.query(Teacher).all()

    def get_by_teacher_id(
        self,
        db: Session,
        teacher_id: str,
    ):
        return (
            db.query(Teacher)
            .filter(
                Teacher.teacher_id == teacher_id
            )
            .first()
        )

    def get_all(
        self,
        db: Session,
    ):

        return db.query(Teacher).all()


pass
pass
pass
pass

pass


class AdminService:

    def get_teachers(self, db: Session):
        teachers = db.query(Teacher).all()
        return [
            {
                "teacher_id": t.teacher_id,
                "name": t.name,
                "department": t.department
            }
            for t in teachers
        ]

    def teacher_report(
        self,
        db: Session,
        teacher_id: str
    ):
        return FeedbackService().teacher_analytics(db, teacher_id)


    def delete_teacher(self, db: Session, teacher_id: str):
        teacher = db.query(Teacher).filter(Teacher.teacher_id == teacher_id).first()
        if not teacher:
            raise HTTPException(status_code=404, detail="Teacher not found")
            
        # Explicitly delete dependent feedback records to prevent ForeignKeyViolation
        question_ids = [q.id for q in teacher.questions]
        if question_ids:
            db.query(Feedback).filter(Feedback.question_id.in_(question_ids)).delete(synchronize_session=False)
            
        db.delete(teacher)
        db.commit()
        return {"message": "Teacher deleted successfully"}

    def admin_dashboard(
        self,
        db: Session
    ):
        # 5‑point rating scale (matches FeedbackService)
        rating_map = {
            "Excellent": 5,
            "Very Good": 4,
            "Good": 3,
            "Average": 2,
            "Needs Improvement": 1,
        }

        teachers = db.query(Teacher).all()
        total_teachers = len(teachers)

        feedbacks = db.query(Feedback).all()
        total_feedbacks = len(feedbacks)

        students = len(set(f.register_no for f in feedbacks))

        # Overall distribution with 5 categories
        distribution = {
            "Excellent": 0,
            "Very Good": 0,
            "Good": 0,
            "Average": 0,
            "Needs Improvement": 0,
        }

        total_score = 0

        for feedback in feedbacks:
            option = (
                db.query(QuestionOption)
                .filter(QuestionOption.id == feedback.option_id)
                .first()
            )

            if option and option.option_text in distribution:
                distribution[option.option_text] += 1
                total_score += rating_map[option.option_text]

        overall_average = (
            round(total_score / total_feedbacks, 2)
            if total_feedbacks else 0
        )

        # Teacher ranking (based on average rating from each teacher's
        # analytics)
        teacher_ranking = []

        for teacher in teachers:
            report = FeedbackService().teacher_analytics(db, teacher.teacher_id)
            # 'average_rating' is inside 'summary'
            avg_rating = report.get("summary", {}).get("average_rating", 0)
            teacher_ranking.append({
                "teacher_id": teacher.teacher_id,
                "teacher_name": teacher.name,
                "department": teacher.department,
                "rating": avg_rating
            })

        teacher_ranking.sort(
            key=lambda x: x["rating"],
            reverse=True
        )

        # Teacher chart (for visualisation)
        teacher_chart = []
        for teacher in teachers:
            report = FeedbackService().teacher_analytics(db, teacher.teacher_id)
            teacher_chart.append({
                "teacher_name": teacher.name,
                "department": teacher.department,
                "rating": report.get("summary", {}).get("average_rating", 0),
                "feedback_count": report.get("summary", {}).get("responses", 0)
            })

        # Department chart
        department_data = {}
        for teacher in teacher_chart:
            dept = teacher["department"]
            if dept not in department_data:
                department_data[dept] = []
            department_data[dept].append(teacher["rating"])

        department_chart = []
        for dept, ratings in department_data.items():
            department_chart.append({
                "department": dept,
                "average_rating": round(sum(ratings) / len(ratings), 2)
            })

        return {
            "total_teachers": total_teachers,
            "total_students": students,
            "total_feedbacks": total_feedbacks,
            "overall_average_rating": overall_average,
            "overall_distribution": distribution,
            "teacher_ranking": teacher_ranking,
            "teacher_chart": teacher_chart,
            "department_chart": department_chart
        }


pass
pass
pass
pass

pass
pass
pass
pass

pass


class FeedbackService:

    def __init__(self):
        self.teacher_repo = TeacherRepository()
        self.question_repo = QuestionRepository()
        self.option_repo = QuestionOptionRepository()
        self.feedback_repo = FeedbackRepository()

    # Teacher Login
    def teacher_login(self, db: Session, teacher_id: str):
        teacher = self.get_teacher(db=db, teacher_id=teacher_id)

        return {
            "message": "Login successful",
            "teacher_id": teacher.teacher_id,
            "teacher_name": teacher.name,
            "department": teacher.department,
        }

    # Get Teacher (Validation)
    def get_teacher(self, db: Session, teacher_id: str):
        teacher = self.teacher_repo.get_by_teacher_id(db, teacher_id)

        if not teacher:
            raise HTTPException(
                status_code=404,
                detail="Invalid Teacher ID",
            )
        return teacher

    # Create 15 Questions
    def create_questions(self, db: Session, data: BulkQuestionCreate):
        teacher = self.get_teacher(db=db, teacher_id=data.teacher_id)

        if self.question_repo.count_by_teacher(db, teacher.id) > 0:
            raise HTTPException(
                status_code=400,
                detail="Questions already exist for this teacher.",
            )

        if len(data.questions) != 15:
            raise HTTPException(
                status_code=400,
                detail="Exactly 15 questions are required.",
            )

        created_questions = []

        try:
            for index, item in enumerate(data.questions, start=1):
                if self.question_repo.get_by_text(
                        db, teacher.id, item.question):
                    raise HTTPException(
                        status_code=400,
                        detail=f"Duplicate question: {item.question}",
                    )

                question = Question(
                    teacher_id=teacher.id,
                    question=item.question,
                    question_order=index,
                )

                question = self.question_repo.create(db, question)

                self.option_repo.create_many(
                    db=db,
                    question_id=question.id,
                    options=item.options,
                )

                created_questions.append(question)

            db.commit()

            return {
                "message": "15 questions created successfully.",
                "teacher_id": data.teacher_id,
                "total_questions": len(created_questions),
            }

        except Exception:
            db.rollback()
            raise

    # Get All Questions
    def get_questions(self, db: Session):
        return self.question_repo.get_all(db)

    # Get Questions By Teacher
    def get_questions_by_teacher(self, db: Session, teacher_id: str):
        teacher = self.get_teacher(db=db, teacher_id=teacher_id)
        return self.question_repo.get_by_teacher(db, teacher.id)

    # Update Question (UPDATED – in-place option update)
    def update_question(
        self,
        db: Session,
        teacher_id: str,
        question_id: int,
        new_question: str,
        options: list[OptionCreate],
    ):
        teacher = self.get_teacher(db=db, teacher_id=teacher_id)

        question = self.question_repo.get_by_id(db, question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        if question.teacher_id != teacher.id:
            raise HTTPException(
                status_code=403,
                detail="You are not allowed to update this question.",
            )

        duplicate = self.question_repo.get_by_text(
            db, teacher.id, new_question)
        if duplicate and duplicate.id != question.id:
            raise HTTPException(
                status_code=400,
                detail="Question already exists.")

        try:
            # 1. Update the question text
            self.question_repo.update(db, question, new_question)

            # 2. Fetch existing options
            existing_options = self.option_repo.get_by_question(
                db, question.id)

            # 3. Validate option count – cannot change the number of options
            if len(existing_options) != len(options):
                raise HTTPException(
                    status_code=400,
                    detail="Cannot change the number of options."
                )

            # 4. Update each option's text in place (keeping same IDs)
            for existing, new in zip(existing_options, options):
                existing.option_text = new.option_text

            # 5. Commit and refresh
            db.commit()
            db.refresh(question)

            return {
                "message": "Question updated successfully.",
                "question_id": question.id,
            }

        except Exception:
            db.rollback()
            raise

    # Delete Question
    def delete_question(self, db: Session, teacher_id: str, question_id: int):
        teacher = self.get_teacher(db=db, teacher_id=teacher_id)

        question = self.question_repo.get_by_id(db, question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        if question.teacher_id != teacher.id:
            raise HTTPException(
                status_code=403,
                detail="You are not allowed to delete this question.",
            )

        self.question_repo.soft_delete(db, question)
        db.commit()

        return {"message": "Question deleted successfully."}

    # Teacher Analytics
    def teacher_analytics(self, db: Session, teacher_id: str):
        # 5‑point rating scale
        rating_map = {
            "Excellent": 5,
            "Very Good": 4,
            "Good": 3,
            "Average": 2,
            "Needs Improvement": 1,
        }

        teacher = db.query(Teacher).filter(
            Teacher.teacher_id == teacher_id).first()

        if not teacher:
            raise HTTPException(status_code=404, detail="Teacher not found.")

        questions = db.query(Question).filter(
            Question.teacher_id == teacher.id).all()

        question_data = []
        for index, q in enumerate(questions, start=1):
            question_data.append(
                {"question_no": index, "question": q.question})

        question_ids = [q.id for q in questions]

        feedback_rows = (
            db.query(Feedback, QuestionOption.option_text)
            .join(QuestionOption, Feedback.option_id == QuestionOption.id)
            .filter(Feedback.question_id.in_(question_ids))
            .all()
        )

    # Overall distribution with 5 categories
        distribution = {
            "Excellent": 0,
            "Very Good": 0,
            "Good": 0,
            "Average": 0,
            "Needs Improvement": 0,
        }
        total_score = 0
        remarks = []

        for feedback, option_text in feedback_rows:
            if option_text in distribution:
                distribution[option_text] += 1
                total_score += rating_map[option_text]

            if feedback.remark:
                remarks.append(feedback.remark)

        total_feedback = len(feedback_rows)

        average_rating = round(
            total_score / total_feedback,
            2) if total_feedback else 0

        question_scores = []
        question_analysis = []

        for q in questions:
            counts = {
                "Excellent": 0,
                "Very Good": 0,
                "Good": 0,
                "Average": 0,
                "Needs Improvement": 0,
            }

            score = 0
            total = 0

            question_feedbacks = (
                db.query(QuestionOption.option_text)
                .join(Feedback, Feedback.option_id == QuestionOption.id)
                .filter(Feedback.question_id == q.id)
                .all()
            )

            for row in question_feedbacks:
                option = row.option_text

                if option in counts:
                    counts[option] += 1
                    score += rating_map[option]
                    total += 1

            avg_score = round(score / total, 2) if total else 0

            question_scores.append({
                "question": q.question,
                "score": avg_score,
            })

            # This dictionary now includes all 5 rating categories
            question_analysis.append({
                "question": q.question,
                "Excellent": counts["Excellent"],
                "Very Good": counts["Very Good"],
                "Good": counts["Good"],
                "Average": counts["Average"],
                "Needs Improvement": counts["Needs Improvement"],
                "score": avg_score,
            })

        best_question = {}
        lowest_question = {}

        if question_scores:
            best_question = max(question_scores, key=lambda x: x["score"])
            lowest_question = min(question_scores, key=lambda x: x["score"])

        return {
            "teacher": {
                "teacher_id": teacher.teacher_id,
                "name": teacher.name,
                "department": teacher.department,
            },
            "summary": {
                "total_questions": len(questions),
                "students": len(set(f.register_no for f, _ in feedback_rows)),
                "responses": total_feedback,
                "average_rating": average_rating,
            },
            "questions": question_data,
            "distribution": distribution,
            "question_analysis": question_analysis,
            "performance": {
                "best_question": best_question,
                "lowest_question": lowest_question
            },
            "remarks": remarks,
        }

    # Student Login
    def student_login(self, db: Session, register_no: str):
        # Convert short number to full register number
        if register_no.isdigit():
            register_no = f"St{int(register_no):03d}"

        # We no longer block login here. We block submission on a per-teacher basis.
        return {
            "allowed": True,
            "message": "Proceed to feedback.",
            "register_no": register_no,
        }

    # Submit Feedback
    def submit_feedback(self, db: Session, request):
        if self.feedback_repo.has_submitted(db, request.register_no, request.teacher_id):
            raise HTTPException(
                status_code=400,
                detail="Feedback already submitted for this teacher.",
            )

        questions = self.question_repo.get_all(db)
        expected_ids = {q.id for q in questions}
        received_ids = {resp.question_id for resp in request.responses}

        if expected_ids != received_ids:
            missing = sorted(expected_ids - received_ids)
            extra = sorted(received_ids - expected_ids)
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Invalid feedback submission.",
                    "missing_question_ids": missing,
                    "unexpected_question_ids": extra,
                },
            )

    # Duplicate question check
        if len({r.question_id for r in request.responses}
               ) != len(request.responses):
            raise HTTPException(
                status_code=400,
                detail="Duplicate questions found.")

        feedbacks = []
        for response in request.responses:
            question = self.question_repo.get_by_id(db, response.question_id)
            if not question:
                raise HTTPException(
                    status_code=404,
                    detail=f"Question {response.question_id} not found.",
                )

            option = self.option_repo.get_by_question_and_order(
                db, response.question_id, response.option_order
            )
            if not option:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid option for Question {response.question_id}",
                )

            feedbacks.append(
                Feedback(
                    register_no=request.register_no,
                    question_id=response.question_id,
                    option_id=option.id,
                    remark=response.remark,
                )
            )

        try:
            self.feedback_repo.create_many(db, feedbacks)
            db.commit()
            return {
                "message": "Feedback submitted successfully.",
                "total_answers": len(feedbacks),
            }
        except Exception:
            db.rollback()
            raise


class FileService:
    def __init__(self, base_dir: Path, extensions: List[str]):
        self.base_dir = base_dir.resolve()
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.extensions = extensions

    def _normalize(self, text: str) -> str:
        """Normalize text: lower‑case, replace separators with spaces, collapse spaces."""
        return " ".join(re.sub(r"[_\-]+", " ", text.lower()).split())

    def _file_metadata(self, path: Path) -> dict:
        stat = path.stat()
        return {
            "name": path.name,
            "size": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime),
        }

    def _read_content(self, path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return ""

    def _search_files(
        self,
        files: List[dict],
        query: str,
        mode: Literal["filename", "content", "both"],
    ) -> List[dict]:
        """
        Rank files by relevance using priority‑based matching.
        """
        if not query:
            return files

        norm_query = self._normalize(query)
        ranked = []

        for file in files:
            filename = file["name"]
            stem = Path(filename).stem
            norm_name = self._normalize(stem)

            # ---- Determine filename match ----
            priority = None
            score = 0

            # 1. Starts with the query (highest priority)
            if norm_name.startswith(norm_query):
                priority = 1
                score = fuzz.ratio(norm_query, norm_name)

            # 2. Contains the query
            elif norm_query in norm_name:
                priority = 2
                score = fuzz.partial_ratio(norm_query, norm_name)

            # 3. Fuzzy match (fallback)
            else:
                fuzzy = max(
                    fuzz.partial_ratio(norm_query, norm_name),
                    fuzz.token_sort_ratio(norm_query, norm_name),
                    fuzz.token_set_ratio(norm_query, norm_name),
                )
                if fuzzy >= 60:
                    priority = 3
                    score = fuzzy

            # ---- Content match (if mode allows) ----
            content_match = False
            if mode in ("content", "both") and priority is None:
                path = self.base_dir / filename
                if path.exists():
                    content = self._read_content(path)
                    norm_content = self._normalize(content)
                    if norm_query in norm_content:
                        content_match = True

            # If we have a content match and no filename match, add it with
            # lower priority
            if content_match and priority is None:
                priority = 4
                score = 800   # fixed high score for content match

            # Skip if no match at all
            if priority is None:
                continue

            # Store the results
            item = file.copy()
            item["priority"] = priority
            item["score"] = score
            ranked.append(item)

    # Sort: priority ascending, score descending, then filename length
    # ascending
        ranked.sort(key=lambda x: (x["priority"], -x["score"], len(x["name"])))
        return ranked

    def _resolve_filename(self, filename: str) -> Path:
        # 1. Try exact match
        path = self.base_dir / filename
        if path.exists():
            return path

    # 2. Try exact match with .txt appended
        if not filename.endswith(".txt"):
            path_with_ext = self.base_dir / f"{filename}.txt"
            if path_with_ext.exists():
                return path_with_ext

    # 3. Fallback to fuzzy search
        files_metadata = []
        for ext in self.extensions:
            for p in self.base_dir.glob(f"*{ext}"):
                files_metadata.append(self._file_metadata(p))

        ranked = self._search_files(files_metadata, filename, mode="filename")
        if ranked:
            # Use the best match
            best_match = ranked[0]["name"]
            return self.base_dir / best_match

        raise HTTPException(status_code=404, detail="File not found")

    def list_files(
        self,
        search: Optional[str] = None,
        mode: Literal["filename", "content", "both"] = "filename",
        sort: str = "name",
    ) -> List[dict]:
        """
        Return all files with optional search and sorting.
        """
        files = []
        for ext in self.extensions:
            for path in self.base_dir.glob(f"*{ext}"):
                files.append(self._file_metadata(path))

        if search:
            files = self._search_files(files, search, mode)
        else:
            # Normal sorting (only when no search)
            if sort == "name":
                files.sort(key=lambda x: x["name"])
            elif sort == "size":
                files.sort(key=lambda x: x["size"])
            elif sort == "modified":
                files.sort(key=lambda x: x["modified"], reverse=True)

        return files

    def read_file(self, filename: str) -> str:
        path = self._resolve_filename(filename)
        if not path.resolve().is_relative_to(self.base_dir):
            raise HTTPException(status_code=400, detail="Invalid filename")
        return path.read_text(encoding="utf-8")

    def create_file(self, filename: str, content: str) -> None:
        if not filename.endswith(".txt"):
            filename = f"{filename}.txt"

    # Check for fuzzy/exact duplicates before creating
        try:
            existing_path = self._resolve_filename(filename)
            if existing_path:
                raise HTTPException(
                    status_code=409,
                    detail=f"A similar file already exists: {existing_path.name}")
        except HTTPException as e:
            if e.status_code == 404:
                # File not found, safe to create!
                pass
            else:
                raise e

        path = self.base_dir / filename
        path.write_text(content, encoding="utf-8")

    def create_binary_file(self, filename: str, content: bytes) -> None:
        try:
            existing_path = self._resolve_filename(filename)
            if existing_path:
                raise HTTPException(
                    status_code=409,
                    detail=f"A similar file already exists: {existing_path.name}")
        except HTTPException as e:
            if e.status_code == 404:
                pass
            else:
                raise e

        path = self.base_dir / filename
        path.write_bytes(content)

    def update_file(self, filename: str, content: str) -> None:
        path = self._resolve_filename(filename)
        path.write_text(content, encoding="utf-8")

    def delete_file(self, filename: str) -> None:
        path = self._resolve_filename(filename)
        path.unlink()


class PDFParser:
    """
    Advanced PDF parser that extracts a hierarchical topic tree using:
    - TOC (most accurate)
    - Font clustering
    - Layout analysis (position, indentation, gaps)
    - Style signatures
    - Header/footer removal
    - Table & image association
    - Confidence scoring
    """

    def __init__(self, pdf_path: str):
        self.doc = fitz.open(pdf_path)
        self.total_pages = len(self.doc)
        self._font_clusters = None
        self._repeated_texts = None
        self._tables_by_page = None
        self._images_by_page = None

    # ------------------------------------------------------------------
    # 1. PDF Outline (TOC) – Most Accurate
    # ------------------------------------------------------------------
    def _get_toc(self) -> List[Tuple[int, str, int]]:
        """Return TOC with hierarchy levels."""
        return self.doc.get_toc(simple=False)

    # ------------------------------------------------------------------
    # 2. Font Clustering – Group font sizes into semantic levels
    # ------------------------------------------------------------------
    def _cluster_font_sizes(self, spans: List[Dict]) -> Dict[float, int]:
        """
        Cluster font sizes into hierarchical levels (1 = largest, 4 = body).
        Uses size gaps to group.
        """
        if not spans:
            return {}

        sizes = sorted({s["size"] for s in spans}, reverse=True)
        if len(sizes) <= 2:
            # Only body and one heading level
            return {s: 1 if s > sizes[-1] else 4 for s in sizes}

    # Cluster: find natural breaks (gap > 2pt)
        clusters = []
        current_cluster = [sizes[0]]
        for s in sizes[1:]:
            if current_cluster[-1] - s > 2.0:
                clusters.append(current_cluster)
                current_cluster = [s]
            else:
                current_cluster.append(s)
        clusters.append(current_cluster)

    # Assign levels: largest cluster = 1 (title), then 2,3,4
        level_map = {}
        for i, cluster in enumerate(clusters, start=1):
            if i > 4:
                i = 4  # cap at 4 levels
            for size in cluster:
                level_map[size] = i

        return level_map

    # ------------------------------------------------------------------
    # 3. Layout Analysis – Extract coordinates for all text blocks
    # ------------------------------------------------------------------
    def _get_blocks(self) -> List[Dict]:
        """Get text blocks sorted by reading order (y then x) for two‑column support."""
        blocks = []
        for page_no in range(1, self.total_pages + 1):
            page = self.doc[page_no - 1]
            for block in page.get_text("dict")["blocks"]:
                if "lines" not in block:
                    continue
                for line in block["lines"]:
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if not text:
                            continue
                        bbox = span["bbox"]
                        blocks.append({
                            "page": page_no,
                            "text": text,
                            "size": round(span["size"], 1),
                            "font": span["font"],
                            "flags": span["flags"],
                            "x0": bbox[0],
                            "y0": bbox[1],
                            "x1": bbox[2],
                            "y1": bbox[3],
                            "width": bbox[2] - bbox[0],
                            "height": bbox[3] - bbox[1],
                            "center_x": (bbox[0] + bbox[2]) / 2,
                            "page_width": page.rect.width,
                        })
    # Sort by page, then y, then x (reading order)
        blocks.sort(key=lambda b: (b["page"], b["y0"], b["x0"]))
        return blocks

    # ------------------------------------------------------------------
    # 4. Vertical Gap Detection
    # ------------------------------------------------------------------
    def _vertical_gap(
            self,
            prev_y: float,
            curr_y: float,
            body_size: float) -> float:
        """Return gap in points between two lines."""
        return curr_y - prev_y

    # ------------------------------------------------------------------
    # 5. Indentation Detection – Use x0 to infer hierarchy level
    # ------------------------------------------------------------------
    def _indentation_level(self, x0: float, page_width: float) -> int:
        """
        Map x0 to a hierarchy level (0 = no indent, 1 = first level, etc.)
        Assumes left margin around 72pt; each indent step ~20pt.
        """
        left_margin = 72.0
        indent = x0 - left_margin
        if indent < 0:
            return 0
        level = int(indent / 20)
        return min(level, 4)  # cap at 4

    # ------------------------------------------------------------------
    # 6. Multi-line Heading Detection – Merge consecutive similar lines
    # ------------------------------------------------------------------
    def _merge_multiline_headings(self, blocks: List[Dict]) -> List[Dict]:
        """Combine consecutive blocks that are both heading candidates."""
        merged = []
        i = 0
        while i < len(blocks):
            current = blocks[i]
            if not current.get("is_heading_candidate", False):
                merged.append(current)
                i += 1
                continue

            # Look ahead for following heading candidates with similar style
            combined_text = current["text"]
            combined_bbox = [
                current["x0"],
                current["y0"],
                current["x1"],
                current["y1"]]
            j = i + 1
            while j < len(blocks) and blocks[j].get(
                    "is_heading_candidate", False):
                # Check if same or very close y0 (same line?) and similar style
                if abs(blocks[j]["y0"] - combined_bbox[1]
                       ) < 5 and blocks[j]["size"] == current["size"]:
                    combined_text += " " + blocks[j]["text"]
                    combined_bbox[2] = max(combined_bbox[2], blocks[j]["x1"])
                    combined_bbox[3] = max(combined_bbox[3], blocks[j]["y1"])
                    j += 1
                else:
                    break

            # Create merged block
            merged_block = current.copy()
            merged_block["text"] = combined_text
            merged_block["x1"] = combined_bbox[2]
            merged_block["y1"] = combined_bbox[3]
            merged_block["width"] = combined_bbox[2] - combined_bbox[0]
            merged_block["height"] = combined_bbox[3] - combined_bbox[1]
            merged.append(merged_block)
            i = j
        return merged

    # ------------------------------------------------------------------
    # 7. Style Signature – Group by (font, size, bold, italic)
    # ------------------------------------------------------------------
    def _style_signature(self, block: Dict) -> str:
        """Create a signature for style grouping."""
        font = block["font"]
        size = block["size"]
        bold = "bold" in font.lower()
        italic = "italic" in font.lower()
        return f"{font}:{size}:{bold}:{italic}"

    # ------------------------------------------------------------------
    # 8. Paragraph Detection – Merge spans into coherent paragraphs
    # ------------------------------------------------------------------
    def _merge_paragraphs(
            self,
            blocks: List[Dict],
            body_size: float) -> List[Dict]:
        """
        Merge consecutive blocks that belong to the same paragraph:
        - Same page
        - Small vertical gap (< 1.5 * body_size)
        - Not a heading candidate
        """
        paragraphs = []
        i = 0
        while i < len(blocks):
            block = blocks[i]
            if block.get("is_heading", False):
                paragraphs.append(block)
                i += 1
                continue

            # Start a paragraph
            para_text = block["text"]
            para_page = block["page"]
            para_bbox = [block["x0"], block["y0"], block["x1"], block["y1"]]
            j = i + 1
            while j < len(blocks):
                next_block = blocks[j]
                if next_block.get("is_heading", False):
                    break
                if next_block["page"] != para_page:
                    break
                # Check vertical gap
                gap = next_block["y0"] - para_bbox[3]
                if gap > body_size * 1.5:
                    break
                # Append to paragraph
                para_text += " " + next_block["text"]
                para_bbox[2] = max(para_bbox[2], next_block["x1"])
                para_bbox[3] = max(para_bbox[3], next_block["y1"])
                j += 1

            # Create paragraph block
            paragraphs.append({
                "page": para_page,
                "text": para_text,
                "x0": para_bbox[0],
                "y0": para_bbox[1],
                "x1": para_bbox[2],
                "y1": para_bbox[3],
                "width": para_bbox[2] - para_bbox[0],
                "height": para_bbox[3] - para_bbox[1],
                "center_x": (para_bbox[0] + para_bbox[2]) / 2,
                "is_heading": False,
                "is_paragraph": True,
            })
            i = j
        return paragraphs

    # ------------------------------------------------------------------
    # 9. Header/Footer Removal (repeated text across pages)
    # ------------------------------------------------------------------
    def _detect_repeated_texts(
            self,
            blocks: List[Dict],
            threshold: float = 0.8) -> set:
        """Return texts that appear on >= threshold fraction of pages."""
        if not blocks:
            return set()

        page_texts = defaultdict(set)
        for block in blocks:
            text = block["text"].strip()
            if len(text) < 5:
                continue
            page_texts[block["page"]].add(text)

        text_counts = Counter()
        for texts in page_texts.values():
            for t in texts:
                text_counts[t] += 1

        repeated = {text for text, count in text_counts.items()
                    if count / self.total_pages >= threshold}
        return repeated

    # ------------------------------------------------------------------
    # 10. Table Detection – Attach tables to nearest preceding topic
    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    # 10. Table Detection – Attach tables to nearest preceding topic
    # ------------------------------------------------------------------
    def _detect_tables(self) -> Dict[int, List[Dict]]:
        """Extract tables per page and store their content + vertical position."""
        tables_by_page = defaultdict(list)

        for page_no in range(1, self.total_pages + 1):
            page = self.doc[page_no - 1]
            tables = page.find_tables()

            if not tables:
                continue

            for table in tables:
                bbox = table.bbox  # (x0, y0, x1, y1)

                # Extract table content as a string (CSV-like)
                try:
                    # 'extract()' returns list of lists
                    rows = table.extract()
                    # Convert to a readable string: one line per row, cells
                    # joined by ' | '
                    text_rows = [
                        " | ".join(
                            str(cell) if cell else "" for cell in row) for row in rows]
                    text = "\n".join(text_rows)
                except AttributeError:
                    # Fallback: extract raw text from the rectangle using
                    # page.get_text()
                    text = page.get_text("text", clip=bbox)

                tables_by_page[page_no].append({
                    "y0": bbox[1],
                    "y1": bbox[3],
                    "text": text.strip(),
                    "bbox": bbox,
                })

        return tables_by_page
    # ------------------------------------------------------------------
    # 11. Image Association – Associate images with topics
    # ------------------------------------------------------------------

    def _detect_images(self) -> Dict[int, List[Dict]]:
        """Extract image positions per page."""
        images_by_page = defaultdict(list)
        for page_no in range(1, self.total_pages + 1):
            page = self.doc[page_no - 1]
            image_list = page.get_images(full=True)
            for img in image_list:
                # Get the image rectangle
                rects = page.get_image_rects(img[0])  # img[0] is xref
                if rects:
                    bbox = rects[0]  # (x0, y0, x1, y1)
                    images_by_page[page_no].append({
                        "y0": bbox[1],
                        "y1": bbox[3],
                        "xref": img[0],
                    })
        return images_by_page

    # ------------------------------------------------------------------
    # 12. Number Pattern Recognition – Build hierarchy from numbers
    # ------------------------------------------------------------------
    def _parse_number_pattern(self, text: str) -> Optional[List[str]]:
        """
        Extract number levels from patterns like:
        1, 1.1, 1.1.1, A, A.1, Appendix A
        Returns list of levels, e.g., ['1','1','1'] for 1.1.1.
        """
    # Match numbered pattern
        match = re.match(r'^(\d+(\.\d+)*)\s+', text)
        if match:
            num_str = match.group(1)
            return num_str.split('.')
    # Match appendix pattern
        match = re.match(r'^(Appendix|App)\s+([A-Z])', text, re.I)
        if match:
            return [match.group(2)]
    # Match single letter with dot: A.
        match = re.match(r'^([A-Z])\.\s+', text)
        if match:
            return [match.group(1)]
        return None

    # ------------------------------------------------------------------
    # 13. Reading Order – already handled by _get_blocks sorting
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # 14. Confidence Score – compute score for a heading candidate
    # ------------------------------------------------------------------
    def _compute_heading_score(self, block: Dict, body_size: float,
                               prev_y: Optional[float],
                               repeated_texts: set,
                               font_levels: Dict[float, int]) -> int:
        """
        Score a block based on rules:
        - Larger font   +3
        - Bold          +2
        - Centered      +2
        - Numbered      +3
        - Large gap     +2
        - Title Case    +1
        - Short text    +1
        - Indentation   (penalty if too deep)
        - Repeated      reject (via repeated_texts)
        """
        text = block["text"].strip()
        if not text:
            return -999

    # Reject pure numbers (page numbers)
        if re.fullmatch(r'\d+(\.\d+)*', text):
            return -999

    # Reject repeated headers/footers
        if text in repeated_texts:
            return -999

        score = 0
        word_count = len(text.split())

    # Font size: compare to body size, but also use clustering levels
        if block["size"] > body_size:
            score += 3

    # Bold
        if "bold" in block["font"].lower():
            score += 2

    # Centered
        page_width = block.get("page_width", 600)
        if abs(block["center_x"] - page_width / 2) < 40:
            score += 2

    # Numbered heading
        if self._parse_number_pattern(text) is not None:
            score += 3

    # Large vertical gap above
        if prev_y is not None and (block["y0"] - prev_y) > body_size * 1.5:
            score += 2

    # Title Case (first letters capital)
        if text.istitle():
            score += 1

    # Short text (≤ 10 words)
        if word_count <= 10:
            score += 1

    # Penalty for long paragraphs (> 20 words)
        if word_count > 20:
            score -= 3

    # Indentation penalty: if deeply indented, might be a subpoint, not heading
        indent_level = self._indentation_level(block["x0"], page_width)
        if indent_level > 2:
            score -= 2

        return score

    # ------------------------------------------------------------------
    # 15. Build a Tree – from flat topics with hierarchy
    # ------------------------------------------------------------------
    def _build_tree(self, topics: List[Dict]) -> Dict:
        """
        Convert flat list of topics with possible number patterns into a nested dict.
        """
        tree = {}
        stack = [(tree, 0)]  # (current_node, depth)

        for topic in topics:
            text = topic["topic"]
            page = topic["page"]
            content = topic["content"]

            # Determine depth from number pattern if exists
            pattern = self._parse_number_pattern(text)
            if pattern:
                depth = len(pattern)
            else:
                # Use indentation or fallback to sequential increment
                depth = 1  # default to top-level

            # Pop stack until we reach the correct depth
            while len(stack) > 1 and stack[-1][1] >= depth:
                stack.pop()

            parent = stack[-1][0]

            # Insert topic
            if text not in parent:
                parent[text] = {
                    "page": page,
                    "content": "",
                    "subtopics": {}
                }

            # Append content to existing or new
            if content:
                if parent[text]["content"]:
                    parent[text]["content"] += "\n" + content
                else:
                    parent[text]["content"] = content

            # Push to stack for nesting
            stack.append((parent[text]["subtopics"], depth))

        return tree

    # ------------------------------------------------------------------
    # Main extraction method – orchestrates everything
    # ------------------------------------------------------------------
    def extract_topics(self) -> Dict:
        """
        Extract a hierarchical topic tree from the PDF.
        First tries TOC; if absent, uses heuristic scoring.
        """
    # 1. Try TOC first
        toc = self._get_toc()
        if toc:
            # Build tree from TOC directly
            tree = {}
            stack = [(tree, 0)]
            for level, title, page in toc:
                # Determine depth
                depth = level  # level is already hierarchical
                while len(stack) > 1 and stack[-1][1] >= depth:
                    stack.pop()
                parent = stack[-1][0]

                # Extract content for this section: from this page to before next topic
                # We'll get raw text for the section pages (simplified)
                content_parts = []
                next_page = self.total_pages + 1
                # Find next topic's page to limit content range
                # For simplicity, we take all text from this page to end
                # In a real system, we'd use the TOC to delimit sections.
                for p in range(page, self.total_pages + 1):
                    content_parts.append(self.doc[p - 1].get_text("text"))

                full_content = " ".join(content_parts).strip()
                if full_content.lower().startswith(title.lower()):
                    full_content = full_content[len(title):].strip()

                parent[title] = {
                    "page": page,
                    "content": full_content,
                    "subtopics": {}
                }
                stack.append((parent[title]["subtopics"], depth))

            return tree

    # No TOC -> use heuristics
        blocks = self._get_blocks()
        if not blocks:
            return {}

    # Detect repeated texts (headers/footers)
        repeated_texts = self._detect_repeated_texts(blocks)

    # Detect tables and images
        self._tables_by_page = self._detect_tables()
        self._images_by_page = self._detect_images()

    # Font clustering
        font_levels = self._cluster_font_sizes(blocks)
        body_size = self.body_font_size()  # fallback

    # Mark heading candidates using confidence score
        for i, block in enumerate(blocks):
            prev_y = blocks[i -
                            1]["y0"] if i > 0 and blocks[i -
                                                         1]["page"] == block["page"] else None
            score = self._compute_heading_score(
                block, body_size, prev_y, repeated_texts, font_levels)
            block["heading_score"] = score
            block["is_heading_candidate"] = score >= 6  # threshold

    # Merge multi-line headings
        merged = self._merge_multiline_headings(blocks)

    # Merge paragraphs (but keep headings separate)
        paragraphs = self._merge_paragraphs(merged, body_size)

    # Now extract topics: iterate and create flat list with hierarchy hints
        topics = []
        current = None
        seen = set()

        for block in paragraphs:
            text = block["text"].strip()
            if not text:
                continue

            if block.get(
                    "is_heading",
                    False) or block.get(
                    "is_heading_candidate",
                    False):
                # It's a heading
                if text in seen:
                    continue
                seen.add(text)

                if current:
                    # Finalize previous topic
                    current["content"] = current["content"].strip()
                    if current["content"]:
                        topics.append(current)

                # Start new topic
                current = {
                    "topic": text, "page": block["page"], "content": "", "score": block.get(
                        "heading_score", 0), "indent": self._indentation_level(
                        block["x0"], block.get(
                            "page_width", 600)), "number_pattern": self._parse_number_pattern(text), }
            else:
                # Append to current topic content
                if current:
                    current["content"] += text + " "

        if current:
            current["content"] = current["content"].strip()
            if current["content"]:
                topics.append(current)

    # Fallback: if no topics found, create one
        if not topics:
            full_text = " ".join(b["text"] for b in blocks)
            topics.append({
                "topic": "Complete Document",
                "page": 1,
                "content": full_text,
                "score": 0,
                "indent": 0,
                "number_pattern": None,
            })

    # Build hierarchical tree
        tree = self._build_tree(topics)

    # Attach tables and images to the nearest preceding topic
    # (For simplicity, we attach them as extra metadata; full integration can be added)
    # We'll add a "tables" and "images" key to each topic node.
        self._attach_tables_and_images(tree)

        return tree

    def _attach_tables_and_images(self, tree: Dict, page_offset: int = 0):
        """Recursively attach tables/images based on page and y-position."""
        for topic, data in tree.items():
            page = data.get("page", 1)
            # Attach tables on same page that are after the topic's y position?
            # Simplified: we'll attach all tables/images on that page.
            tables = self._tables_by_page.get(page, [])
            images = self._images_by_page.get(page, [])
            if tables:
                data["tables"] = tables
            if images:
                data["images"] = images
            # Recursively process subtopics
            if "subtopics" in data and data["subtopics"]:
                self._attach_tables_and_images(data["subtopics"], page)

    # ------------------------------------------------------------------
    # Helper: body font size (fallback)
    # ------------------------------------------------------------------
    def body_font_size(self) -> float:
        """Return the most common font size."""
        blocks = self._get_blocks()
        if not blocks:
            return 12.0
        sizes = [b["size"] for b in blocks]
        return Counter(sizes).most_common(1)[0][0]

    # ------------------------------------------------------------------
    # Optional: flatten tree to list for backward compatibility
    # ------------------------------------------------------------------
    def flatten_tree(self, tree: Dict, parent: str = "") -> List[Dict]:
        """Flatten nested tree into a list of topics with hierarchy info."""
        result = []
        for topic, data in tree.items():
            entry = {
                "topic": topic,
                "page": data.get("page", 1),
                "content": data.get("content", ""),
                "parent": parent,
            }
            result.append(entry)
            if "subtopics" in data and data["subtopics"]:
                result.extend(
                    self.flatten_tree(
                        data["subtopics"],
                        parent=topic))
        return result
# from fastapi import HTTPException
# from sqlalchemy.orm import Session

# from models.student import Student
# from repositories.student_repository import StudentRepository


# class StudentService:

#     def __init__(self):
#         self.repository = StudentRepository()

#     def create_student(
#         self,
#         db: Session,
#         register_no: str,
#         name: str,
#         department: str,
#         year: int,
#         section: str,
#     ):
#         existing = self.repository.get_by_register_no(
#             db,
#             register_no,
#         )

#         if existing:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Register number already exists",
#             )

#         student = Student(
#             register_no=register_no,
#             name=name,
#             department=department,
#             year=year,
#             section=section,
#         )

#         return self.repository.create(db, student)

#     def get_students(self, db: Session):
#         return self.repository.get_all(db)


pass
pass
pass
pass
pass
pass

admin_router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

admin_service = AdminService()


class AdminCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50,
                          description="Username must be between 3 and 50 characters")
    password: str = Field(...,
                          min_length=8,
                          description="Password must be at least 8 characters long")

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not any(char.isupper() for char in v):
            raise ValueError(
                'Password must contain at least one uppercase letter')
        if not any(char.isdigit() for char in v):
            raise ValueError('Password must contain at least one number')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError(
                'Password must contain at least one symbol (!@#$%^&* etc.)')
        return v


@admin_router.post("/register")
def admin_register(
    admin_in: AdminCreate,
    db: Session = Depends(get_db)
):
    existing_admin = db.query(Admin).filter(
        Admin.username == admin_in.username).first()
    if existing_admin:
        raise HTTPException(
            status_code=400,
            detail="Username already registered"
        )
    new_admin = Admin(
        username=admin_in.username,
        password=hash_password(admin_in.password)
    )
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return {
        "message": "Admin registered successfully",
        "username": new_admin.username}


@admin_router.post("/login")
def admin_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    pass
    pass

    admin = (
        db.query(Admin)
        .filter(Admin.username == form_data.username)
        .first()
    )

    if not admin or not verify_password(form_data.password, admin.password):
        raise HTTPException(
            status_code=401,
            detail="Invalid Admin Login"
        )

    access_token = create_access_token(
        data={"sub": admin.username, "role": "admin"})
    refresh_token = create_refresh_token(
        data={"sub": admin.username, "role": "admin"})

    db_token = RefreshToken(user_id=admin.username, token=refresh_token)
    db.add(db_token)
    db.commit()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "refresh_token": refresh_token,
        "admin_id": admin.id
    }


@admin_router.get("/dashboard")
def admin_dashboard(
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return admin_service.admin_dashboard(db)


@admin_router.get("/teachers")
def get_all_teachers(
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return admin_service.get_teachers(db)


@admin_router.post("/teachers")
def create_teacher(
    teacher_data: TeacherCreate,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    pass
    pass

    existing = db.query(Teacher).filter(
        (Teacher.teacher_id == teacher_data.teacher_id) |
        (Teacher.email == teacher_data.email)
    ).first()

    if existing:
        raise HTTPException(status_code=400,
                            detail="Teacher ID or Email already exists")

    new_teacher = Teacher(
        teacher_id=teacher_data.teacher_id,
        name=teacher_data.name,
        department=teacher_data.department,
        email=teacher_data.email,
        password_hash=hash_password(teacher_data.password)
    )
    db.add(new_teacher)
    db.commit()
    db.refresh(new_teacher)

    return {"message": "Teacher created successfully",
            "teacher_id": new_teacher.teacher_id}


@admin_router.put("/teachers/{teacher_id}")
def update_teacher(
    teacher_id: str,
    teacher_update: TeacherUpdate,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    teacher = db.query(Teacher).filter(Teacher.teacher_id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")

    if teacher_update.name is not None:
        teacher.name = teacher_update.name
    if teacher_update.department is not None:
        teacher.department = teacher_update.department
    if teacher_update.email is not None:
        teacher.email = teacher_update.email
    if teacher_update.password is not None and teacher_update.password != "":
        teacher.password_hash = hash_password(teacher_update.password)

    db.commit()
    db.refresh(teacher)
    return {"message": "Teacher updated successfully"}



@admin_router.delete("/teachers/{teacher_id}")
def delete_teacher(
    teacher_id: str,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return admin_service.delete_teacher(db, teacher_id)

@admin_router.get("/teachers/{teacher_id}/report")
def teacher_report(
    teacher_id: str,
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    return admin_service.teacher_report(db, teacher_id)


@admin_router.get("/feedback")
def get_all_feedback(
    db: Session = Depends(get_db),
    admin: dict = Depends(get_current_admin)
):
    pass
    pass
    pass

    feedbacks = db.query(Feedback).all()

    result = []
    for feedback in feedbacks:
        question = db.query(Question).filter(
            Question.id == feedback.question_id).first()
        option = db.query(QuestionOption).filter(
            QuestionOption.id == feedback.option_id).first()
        teacher = db.query(Teacher).filter(
            Teacher.id == question.teacher_id).first() if question else None

        result.append(
            {
                "Feedback ID": feedback.id,
                "Student Reg No": feedback.register_no,
                "Teacher": teacher.name if teacher else "Unknown",
                "Question": question.question if question else "Unknown",
                "Rating": option.option_text if option else "Unknown",
                "Remark": feedback.remark or ""
            }
        )

    return result


pass
pass

pass
pass

#  schemas\users.py  D:\PDF_Retrival\schemas\users.py
auth_router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@auth_router.post("/register")
def register(
    user: UserRegister,
    db: Session = Depends(get_db)
):

    existing_username = (
        db.query(User)
        .filter(User.username == user.username)
        .first()
    )

    if existing_username:
        raise HTTPException(
            status_code=409,
            detail="Username already exists"
        )

    existing_email = (
        db.query(User)
        .filter(User.email == user.email)
        .first()
    )

    if existing_email:
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password_hash=hash_password(user.password),
        role="User"
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully"
    }


@auth_router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    pass
    pass

    db_user = db.query(User).filter(
        User.username == form_data.username).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password")

    if not verify_password(form_data.password, db_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password")

    access_token = create_access_token(
        data={"sub": db_user.username, "role": db_user.role})
    refresh_token = create_refresh_token(
        data={"sub": db_user.username, "role": db_user.role})

    db_token = RefreshToken(user_id=db_user.username, token=refresh_token)
    db.add(db_token)
    db.commit()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "refresh_token": refresh_token,
        "username": db_user.username
    }


@auth_router.post("/teacher/login")
def teacher_login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    pass
    pass
    pass

    teacher = db.query(Teacher).filter(
        Teacher.teacher_id == form_data.username).first()
    if not teacher or not verify_password(
            form_data.password, teacher.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Teacher ID or password")

    access_token = create_access_token(
        data={"sub": teacher.teacher_id, "role": "teacher"})
    refresh_token = create_refresh_token(
        data={"sub": teacher.teacher_id, "role": "teacher"})

    db_token = RefreshToken(user_id=teacher.teacher_id, token=refresh_token)
    db.add(db_token)
    db.commit()

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "refresh_token": refresh_token,
        "teacher_id": teacher.teacher_id
    }


pass

pass
pass

pass

feedback_router = APIRouter(
    prefix="/feedback",
)

feedback_service = FeedbackService()


# Teacher APIs

@feedback_router.post(
    "/teachers/login",
    tags=["Teacher"],
    summary="Teacher Login",
)
def teacher_login(
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return feedback_service.teacher_login(
        db=db,
        teacher_id=teacher_id,
    )


@feedback_router.get(
    "/questions",
    tags=["Teacher"],
    summary="Get All Questions",
    response_model=list[QuestionResponse],
)
def get_questions(
    db: Session = Depends(get_db),
):
    return feedback_service.get_questions(db)


@feedback_router.post(
    "/questions",
    tags=["Teacher"],
    summary="Create 15 Questions",
)
def create_questions(
    request: BulkQuestionCreate,
    db: Session = Depends(get_db),
):
    return feedback_service.create_questions(
        db=db,
        data=request,
    )


@feedback_router.put(
    "/questions/{question_id}",
    tags=["Teacher"],
    summary="Update Question",
)
def update_question(
    question_id: int,
    request: QuestionUpdate,
    db: Session = Depends(get_db),
):
    return feedback_service.update_question(
        db=db,
        teacher_id=request.teacher_id,
        question_id=question_id,
        new_question=request.question,
        options=request.options,
    )


@feedback_router.delete(
    "/questions/{question_id}",
    tags=["Teacher"],
    summary="Delete Question",
)
def delete_question(
    question_id: int,
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return feedback_service.delete_question(
        db=db,
        teacher_id=teacher_id,
        question_id=question_id,
    )


@feedback_router.get(
    "/teachers/{teacher_id}/questions",
    tags=["Teacher"],
    summary="Get Questions By Teacher",
    response_model=list[QuestionResponse],
)
def get_questions_by_teacher(
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return feedback_service.get_questions_by_teacher(
        db=db,
        teacher_id=teacher_id,
    )


@feedback_router.get(
    "/teachers/{teacher_id}/analytics",
    tags=["Teacher"],
    summary="Teacher Analytics Dashboard",
)
def teacher_analytics(
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return feedback_service.teacher_analytics(
        db=db,
        teacher_id=teacher_id,
    )


# Student APIs

@feedback_router.post(
    "/student/login",
    tags=["Student"],
    summary="Student Login",
)
def student_login(
    register_no: str,
    db: Session = Depends(get_db),
):
    return feedback_service.student_login(
        db=db,
        register_no=register_no,
    )


@feedback_router.get(
    "/student/subjects",
    tags=["Student"],
    summary="Get Subjects and Teachers",
)
def get_student_subjects(
    register_no: str,
    db: Session = Depends(get_db),
):
    teachers = db.query(Teacher).all()
    results = []
    for t in teachers:
        submitted = feedback_service.feedback_repo.has_submitted(db, register_no, t.teacher_id) is not None
        results.append({
            "teacher_id": t.teacher_id, 
            "name": t.name, 
            "department": t.department, 
            "subject": t.subject,
            "has_submitted": submitted
        })
    return results

@feedback_router.get(
    "/student/questions/{teacher_id}",
    tags=["Student"],
    summary="Get Questions for Feedback by Teacher",
    response_model=list[QuestionResponse],
)
def get_student_questions(
    teacher_id: str,
    db: Session = Depends(get_db),
):
    return feedback_service.get_questions_by_teacher(db=db, teacher_id=teacher_id)


@feedback_router.post(
    "/submit",
    tags=["Student"],
    summary="Submit Feedback",
)
def submit_feedback(
    request: FeedbackCreate,
    db: Session = Depends(get_db),
):
    return feedback_service.submit_feedback(
        db=db,
        request=request,
    )


pass
pass

files_router = APIRouter(prefix="/files", tags=["Files"])

# Configuration: which extensions to include
FILE_EXTENSIONS = [".txt", ".pdf"]

# Instantiate service (with dependency injection you'd pass this)
file_service = FileService(
    base_dir=Path("data").resolve(),
    extensions=FILE_EXTENSIONS)


@files_router.get("", response_model=FileListResponse)
def list_files(
    search: Optional[str] = None,
    mode: Literal["filename", "content", "both"] = Query("filename", description="Search mode"),
    sort: str = Query("name", pattern="^(name|size|modified)$"),
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max items to return"),
):
    """
    List all files with optional fuzzy search, sorting, and pagination.
    """
    files = file_service.list_files(search=search, mode=mode, sort=sort)
    total = len(files)
    files = files[skip: skip + limit]
    files = [FileInfo(**f) if isinstance(f, dict) else f for f in files]
    return FileListResponse(total=total, skip=skip, limit=limit, files=files)


@files_router.get("/{filename}", response_model=FileResponse)
def read_file(filename: str):
    """
    Retrieve the full content of a single file.
    """
    validate_filename(filename)
    content = file_service.read_file(filename)
    return FileResponse(file_name=filename, content=content)


@files_router.post("",
                   status_code=status.HTTP_201_CREATED,
                   response_model=dict)
def create_file(data: FileCreate):
    """
    Create a new text file.
    """
    validate_filename(data.file_name)
    file_service.create_file(data.file_name, data.content)
    return {"message": "File created successfully"}


@files_router.post("/upload",
                   status_code=status.HTTP_201_CREATED,
                   response_model=dict)
def upload_file(file: UploadFile = File(...)):
    """
    Upload a binary file (e.g. PDF).
    """
    validate_filename(file.filename)
    content = file.file.read()
    file_service.create_binary_file(file.filename, content)
    return {"message": "File uploaded successfully"}


@files_router.get("/download/{filename}")
def download_file(filename: str):
    """
    Download the file.
    """
    validate_filename(filename)
    path = file_service._resolve_filename(filename)
    return FastAPIFileResponse(path)


@files_router.put("/{filename}",
                  status_code=status.HTTP_200_OK,
                  response_model=dict)
def update_file(filename: str, data: FileUpdate):
    """
    Overwrite the content of an existing file.
    """
    validate_filename(filename)
    file_service.update_file(filename, data.content)
    return {"message": "File updated successfully"}


@files_router.delete("/{filename}", status_code=status.HTTP_204_NO_CONTENT)
def delete_file(filename: str):
    """
    Delete a file.
    """
    validate_filename(filename)
    file_service.delete_file(filename)
    # No content returned


def validate_filename(filename: str) -> None:
    """
    Ensure the filename contains only safe characters.
    """
    if not re.fullmatch(r"[A-Za-z0-9_ \-\.]+", filename):
        raise HTTPException(status_code=400, detail="Invalid filename")


pass
pass

teacher_router = APIRouter(
    prefix="/teacher",
    tags=["Teacher"],
    dependencies=[Depends(get_current_teacher)]
)


app = FastAPI(title='Feedback System API')
app.include_router(admin_router)
app.include_router(auth_router)
app.include_router(feedback_router)
app.include_router(files_router)
app.include_router(teacher_router)
