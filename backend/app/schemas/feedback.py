from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict, EmailStr
import re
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


