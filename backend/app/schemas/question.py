from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict, EmailStr
import re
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


