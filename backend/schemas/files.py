from datetime import datetime
from typing import List

from pydantic import BaseModel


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