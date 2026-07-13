from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict, EmailStr
import re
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


