from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict, EmailStr
import re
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


