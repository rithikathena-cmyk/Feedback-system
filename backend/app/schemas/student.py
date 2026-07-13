from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict, EmailStr
import re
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


