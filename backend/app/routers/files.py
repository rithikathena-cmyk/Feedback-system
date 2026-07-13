from app.security import get_current_admin, get_current_teacher, get_current_user_token
from fastapi import Query, status
from typing import Literal
from app.schemas import *
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import FileResponse as FastAPIFileResponse
from typing import List
from app.services import FileService
from app.schemas import FileCreate, FileUpdate, FileInfo, FileResponse, FileListResponse
files_router = APIRouter(prefix="/files", tags=["Files"])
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

