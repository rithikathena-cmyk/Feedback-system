from typing import Any, Literal, Optional, List, Dict, Tuple
from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session
import os
import uuid
import shutil
from pathlib import Path
from datetime import datetime
from rapidfuzz import fuzz
import fitz
from collections import Counter, defaultdict
from app.security import get_current_admin, get_current_teacher, hash_password, verify_password, create_access_token, create_refresh_token
from app.models import Admin, Teacher, User, RefreshToken, Feedback, Question
from app.schemas import *
from app.repositories import FeedbackRepository, QuestionRepository, QuestionOptionRepository, TeacherRepository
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


