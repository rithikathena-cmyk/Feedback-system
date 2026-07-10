from fastapi import APIRouter, UploadFile, File, HTTPException
import os
import shutil
import uuid
from pathlib import Path
from services.pdf_parser import PDFParser

router = APIRouter(
    prefix="/teacher",
    tags=["Teacher"]
)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ALLOWED_EXTENSIONS = {".pdf"}

@router.post("/{teacher_id}/upload-pdf")
async def upload_pdf(teacher_id: str, file: UploadFile = File(...)):
    """
    Upload a PDF, parse its structure using the advanced PDFParser,
    and return the flattened list of topics.
    """
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Only {', '.join(ALLOWED_EXTENSIONS)} files are allowed."
        )

    unique_id = uuid.uuid4().hex[:8]
    safe_filename = f"{unique_id}_{file.filename}"
    filepath = os.path.join(UPLOAD_FOLDER, safe_filename)

    try:
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
    finally:
        await file.close()

    try:
        parser = PDFParser(filepath)
        topic_tree = parser.extract_topics()
        flat_topics = parser.flatten_tree(topic_tree)
    except Exception as e:
        os.remove(filepath)
        raise HTTPException(
            status_code=422,
            detail=f"PDF parsing failed: {str(e)}"
        )

    return {
        "filename": file.filename,
        "saved_as": safe_filename,
        "total_topics": len(flat_topics),
        "topic_tree": topic_tree,
        "topics_flat": flat_topics
    }
