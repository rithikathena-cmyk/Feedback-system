from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict, EmailStr
import re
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


