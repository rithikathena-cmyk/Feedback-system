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
class PDFParser:
    """
    Advanced PDF parser that extracts a hierarchical topic tree using:
    - TOC (most accurate)
    - Font clustering
    - Layout analysis (position, indentation, gaps)
    - Style signatures
    - Header/footer removal
    - Table & image association
    - Confidence scoring
    """

    def __init__(self, pdf_path: str):
        self.doc = fitz.open(pdf_path)
        self.total_pages = len(self.doc)
        self._font_clusters = None
        self._repeated_texts = None
        self._tables_by_page = None
        self._images_by_page = None

    # ------------------------------------------------------------------
    # 1. PDF Outline (TOC) – Most Accurate
    # ------------------------------------------------------------------
    def _get_toc(self) -> List[Tuple[int, str, int]]:
        """Return TOC with hierarchy levels."""
        return self.doc.get_toc(simple=False)

    # ------------------------------------------------------------------
    # 2. Font Clustering – Group font sizes into semantic levels
    # ------------------------------------------------------------------
    def _cluster_font_sizes(self, spans: List[Dict]) -> Dict[float, int]:
        """
        Cluster font sizes into hierarchical levels (1 = largest, 4 = body).
        Uses size gaps to group.
        """
        if not spans:
            return {}

        sizes = sorted({s["size"] for s in spans}, reverse=True)
        if len(sizes) <= 2:
            # Only body and one heading level
            return {s: 1 if s > sizes[-1] else 4 for s in sizes}

    # Cluster: find natural breaks (gap > 2pt)
        clusters = []
        current_cluster = [sizes[0]]
        for s in sizes[1:]:
            if current_cluster[-1] - s > 2.0:
                clusters.append(current_cluster)
                current_cluster = [s]
            else:
                current_cluster.append(s)
        clusters.append(current_cluster)

    # Assign levels: largest cluster = 1 (title), then 2,3,4
        level_map = {}
        for i, cluster in enumerate(clusters, start=1):
            if i > 4:
                i = 4  # cap at 4 levels
            for size in cluster:
                level_map[size] = i

        return level_map

    # ------------------------------------------------------------------
    # 3. Layout Analysis – Extract coordinates for all text blocks
    # ------------------------------------------------------------------
    def _get_blocks(self) -> List[Dict]:
        """Get text blocks sorted by reading order (y then x) for two‑column support."""
        blocks = []
        for page_no in range(1, self.total_pages + 1):
            page = self.doc[page_no - 1]
            for block in page.get_text("dict")["blocks"]:
                if "lines" not in block:
                    continue
                for line in block["lines"]:
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if not text:
                            continue
                        bbox = span["bbox"]
                        blocks.append({
                            "page": page_no,
                            "text": text,
                            "size": round(span["size"], 1),
                            "font": span["font"],
                            "flags": span["flags"],
                            "x0": bbox[0],
                            "y0": bbox[1],
                            "x1": bbox[2],
                            "y1": bbox[3],
                            "width": bbox[2] - bbox[0],
                            "height": bbox[3] - bbox[1],
                            "center_x": (bbox[0] + bbox[2]) / 2,
                            "page_width": page.rect.width,
                        })
    # Sort by page, then y, then x (reading order)
        blocks.sort(key=lambda b: (b["page"], b["y0"], b["x0"]))
        return blocks

    # ------------------------------------------------------------------
    # 4. Vertical Gap Detection
    # ------------------------------------------------------------------
    def _vertical_gap(
            self,
            prev_y: float,
            curr_y: float,
            body_size: float) -> float:
        """Return gap in points between two lines."""
        return curr_y - prev_y

    # ------------------------------------------------------------------
    # 5. Indentation Detection – Use x0 to infer hierarchy level
    # ------------------------------------------------------------------
    def _indentation_level(self, x0: float, page_width: float) -> int:
        """
        Map x0 to a hierarchy level (0 = no indent, 1 = first level, etc.)
        Assumes left margin around 72pt; each indent step ~20pt.
        """
        left_margin = 72.0
        indent = x0 - left_margin
        if indent < 0:
            return 0
        level = int(indent / 20)
        return min(level, 4)  # cap at 4

    # ------------------------------------------------------------------
    # 6. Multi-line Heading Detection – Merge consecutive similar lines
    # ------------------------------------------------------------------
    def _merge_multiline_headings(self, blocks: List[Dict]) -> List[Dict]:
        """Combine consecutive blocks that are both heading candidates."""
        merged = []
        i = 0
        while i < len(blocks):
            current = blocks[i]
            if not current.get("is_heading_candidate", False):
                merged.append(current)
                i += 1
                continue

            # Look ahead for following heading candidates with similar style
            combined_text = current["text"]
            combined_bbox = [
                current["x0"],
                current["y0"],
                current["x1"],
                current["y1"]]
            j = i + 1
            while j < len(blocks) and blocks[j].get(
                    "is_heading_candidate", False):
                # Check if same or very close y0 (same line?) and similar style
                if abs(blocks[j]["y0"] - combined_bbox[1]
                       ) < 5 and blocks[j]["size"] == current["size"]:
                    combined_text += " " + blocks[j]["text"]
                    combined_bbox[2] = max(combined_bbox[2], blocks[j]["x1"])
                    combined_bbox[3] = max(combined_bbox[3], blocks[j]["y1"])
                    j += 1
                else:
                    break

            # Create merged block
            merged_block = current.copy()
            merged_block["text"] = combined_text
            merged_block["x1"] = combined_bbox[2]
            merged_block["y1"] = combined_bbox[3]
            merged_block["width"] = combined_bbox[2] - combined_bbox[0]
            merged_block["height"] = combined_bbox[3] - combined_bbox[1]
            merged.append(merged_block)
            i = j
        return merged

    # ------------------------------------------------------------------
    # 7. Style Signature – Group by (font, size, bold, italic)
    # ------------------------------------------------------------------
    def _style_signature(self, block: Dict) -> str:
        """Create a signature for style grouping."""
        font = block["font"]
        size = block["size"]
        bold = "bold" in font.lower()
        italic = "italic" in font.lower()
        return f"{font}:{size}:{bold}:{italic}"

    # ------------------------------------------------------------------
    # 8. Paragraph Detection – Merge spans into coherent paragraphs
    # ------------------------------------------------------------------
    def _merge_paragraphs(
            self,
            blocks: List[Dict],
            body_size: float) -> List[Dict]:
        """
        Merge consecutive blocks that belong to the same paragraph:
        - Same page
        - Small vertical gap (< 1.5 * body_size)
        - Not a heading candidate
        """
        paragraphs = []
        i = 0
        while i < len(blocks):
            block = blocks[i]
            if block.get("is_heading", False):
                paragraphs.append(block)
                i += 1
                continue

            # Start a paragraph
            para_text = block["text"]
            para_page = block["page"]
            para_bbox = [block["x0"], block["y0"], block["x1"], block["y1"]]
            j = i + 1
            while j < len(blocks):
                next_block = blocks[j]
                if next_block.get("is_heading", False):
                    break
                if next_block["page"] != para_page:
                    break
                # Check vertical gap
                gap = next_block["y0"] - para_bbox[3]
                if gap > body_size * 1.5:
                    break
                # Append to paragraph
                para_text += " " + next_block["text"]
                para_bbox[2] = max(para_bbox[2], next_block["x1"])
                para_bbox[3] = max(para_bbox[3], next_block["y1"])
                j += 1

            # Create paragraph block
            paragraphs.append({
                "page": para_page,
                "text": para_text,
                "x0": para_bbox[0],
                "y0": para_bbox[1],
                "x1": para_bbox[2],
                "y1": para_bbox[3],
                "width": para_bbox[2] - para_bbox[0],
                "height": para_bbox[3] - para_bbox[1],
                "center_x": (para_bbox[0] + para_bbox[2]) / 2,
                "is_heading": False,
                "is_paragraph": True,
            })
            i = j
        return paragraphs

    # ------------------------------------------------------------------
    # 9. Header/Footer Removal (repeated text across pages)
    # ------------------------------------------------------------------
    def _detect_repeated_texts(
            self,
            blocks: List[Dict],
            threshold: float = 0.8) -> set:
        """Return texts that appear on >= threshold fraction of pages."""
        if not blocks:
            return set()

        page_texts = defaultdict(set)
        for block in blocks:
            text = block["text"].strip()
            if len(text) < 5:
                continue
            page_texts[block["page"]].add(text)

        text_counts = Counter()
        for texts in page_texts.values():
            for t in texts:
                text_counts[t] += 1

        repeated = {text for text, count in text_counts.items()
                    if count / self.total_pages >= threshold}
        return repeated

    # ------------------------------------------------------------------
    # 10. Table Detection – Attach tables to nearest preceding topic
    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    # 10. Table Detection – Attach tables to nearest preceding topic
    # ------------------------------------------------------------------
    def _detect_tables(self) -> Dict[int, List[Dict]]:
        """Extract tables per page and store their content + vertical position."""
        tables_by_page = defaultdict(list)

        for page_no in range(1, self.total_pages + 1):
            page = self.doc[page_no - 1]
            tables = page.find_tables()

            if not tables:
                continue

            for table in tables:
                bbox = table.bbox  # (x0, y0, x1, y1)

                # Extract table content as a string (CSV-like)
                try:
                    # 'extract()' returns list of lists
                    rows = table.extract()
                    # Convert to a readable string: one line per row, cells
                    # joined by ' | '
                    text_rows = [
                        " | ".join(
                            str(cell) if cell else "" for cell in row) for row in rows]
                    text = "\n".join(text_rows)
                except AttributeError:
                    # Fallback: extract raw text from the rectangle using
                    # page.get_text()
                    text = page.get_text("text", clip=bbox)

                tables_by_page[page_no].append({
                    "y0": bbox[1],
                    "y1": bbox[3],
                    "text": text.strip(),
                    "bbox": bbox,
                })

        return tables_by_page
    # ------------------------------------------------------------------
    # 11. Image Association – Associate images with topics
    # ------------------------------------------------------------------

    def _detect_images(self) -> Dict[int, List[Dict]]:
        """Extract image positions per page."""
        images_by_page = defaultdict(list)
        for page_no in range(1, self.total_pages + 1):
            page = self.doc[page_no - 1]
            image_list = page.get_images(full=True)
            for img in image_list:
                # Get the image rectangle
                rects = page.get_image_rects(img[0])  # img[0] is xref
                if rects:
                    bbox = rects[0]  # (x0, y0, x1, y1)
                    images_by_page[page_no].append({
                        "y0": bbox[1],
                        "y1": bbox[3],
                        "xref": img[0],
                    })
        return images_by_page

    # ------------------------------------------------------------------
    # 12. Number Pattern Recognition – Build hierarchy from numbers
    # ------------------------------------------------------------------
    def _parse_number_pattern(self, text: str) -> Optional[List[str]]:
        """
        Extract number levels from patterns like:
        1, 1.1, 1.1.1, A, A.1, Appendix A
        Returns list of levels, e.g., ['1','1','1'] for 1.1.1.
        """
    # Match numbered pattern
        match = re.match(r'^(\d+(\.\d+)*)\s+', text)
        if match:
            num_str = match.group(1)
            return num_str.split('.')
    # Match appendix pattern
        match = re.match(r'^(Appendix|App)\s+([A-Z])', text, re.I)
        if match:
            return [match.group(2)]
    # Match single letter with dot: A.
        match = re.match(r'^([A-Z])\.\s+', text)
        if match:
            return [match.group(1)]
        return None

    # ------------------------------------------------------------------
    # 13. Reading Order – already handled by _get_blocks sorting
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # 14. Confidence Score – compute score for a heading candidate
    # ------------------------------------------------------------------
    def _compute_heading_score(self, block: Dict, body_size: float,
                               prev_y: Optional[float],
                               repeated_texts: set,
                               font_levels: Dict[float, int]) -> int:
        """
        Score a block based on styling and layout rules.
        """
        text = block["text"].strip()
        if not text or re.fullmatch(r'\d+(\.\d+)*', text) or text in repeated_texts:
            return -999

        word_count = len(text.split())
        page_width = block.get("page_width", 600)
        indent_level = self._indentation_level(block["x0"], page_width)

        # Rules mapping: condition -> score_change
        rules = [
            (block["size"] > body_size, 3),
            ("bold" in block["font"].lower(), 2),
            (abs(block["center_x"] - page_width / 2) < 40, 2),
            (self._parse_number_pattern(text) is not None, 3),
            (prev_y is not None and (block["y0"] - prev_y) > body_size * 1.5, 2),
            (text.istitle(), 1),
            (word_count <= 10, 1),
            (word_count > 20, -3),
            (indent_level > 2, -2),
        ]

        return sum(score for condition, score in rules if condition)

    # ------------------------------------------------------------------
    # 15. Build a Tree – from flat topics with hierarchy
    # ------------------------------------------------------------------
    def _build_tree(self, topics: List[Dict]) -> Dict:
        """
        Convert flat list of topics with possible number patterns into a nested dict.
        """
        tree = {}
        stack = [(tree, 0)]  # (current_node, depth)

        for topic in topics:
            text = topic["topic"]
            page = topic["page"]
            content = topic["content"]

            # Determine depth from number pattern if exists
            pattern = self._parse_number_pattern(text)
            if pattern:
                depth = len(pattern)
            else:
                # Use indentation or fallback to sequential increment
                depth = 1  # default to top-level

            # Pop stack until we reach the correct depth
            while len(stack) > 1 and stack[-1][1] >= depth:
                stack.pop()

            parent = stack[-1][0]

            # Insert topic
            if text not in parent:
                parent[text] = {
                    "page": page,
                    "content": "",
                    "subtopics": {}
                }

            # Append content to existing or new
            if content:
                if parent[text]["content"]:
                    parent[text]["content"] += "\n" + content
                else:
                    parent[text]["content"] = content

            # Push to stack for nesting
            stack.append((parent[text]["subtopics"], depth))

        return tree

    # ------------------------------------------------------------------
    # Main extraction method – orchestrates everything
    # ------------------------------------------------------------------
    def extract_topics(self) -> Dict:
        """
        Extract a hierarchical topic tree from the PDF.
        First tries TOC; if absent, uses heuristic scoring.
        """
    # 1. Try TOC first
        toc = self._get_toc()
        if toc:
            # Build tree from TOC directly
            tree = {}
            stack = [(tree, 0)]
            for level, title, page in toc:
                # Determine depth
                depth = level  # level is already hierarchical
                while len(stack) > 1 and stack[-1][1] >= depth:
                    stack.pop()
                parent = stack[-1][0]

                # Extract content for this section: from this page to before next topic
                # We'll get raw text for the section pages (simplified)
                content_parts = []
                next_page = self.total_pages + 1
                # Find next topic's page to limit content range
                # For simplicity, we take all text from this page to end
                # In a real system, we'd use the TOC to delimit sections.
                for p in range(page, self.total_pages + 1):
                    content_parts.append(self.doc[p - 1].get_text("text"))

                full_content = " ".join(content_parts).strip()
                if full_content.lower().startswith(title.lower()):
                    full_content = full_content[len(title):].strip()

                parent[title] = {
                    "page": page,
                    "content": full_content,
                    "subtopics": {}
                }
                stack.append((parent[title]["subtopics"], depth))

            return tree

    # No TOC -> use heuristics
        blocks = self._get_blocks()
        if not blocks:
            return {}

    # Detect repeated texts (headers/footers)
        repeated_texts = self._detect_repeated_texts(blocks)

    # Detect tables and images
        self._tables_by_page = self._detect_tables()
        self._images_by_page = self._detect_images()

    # Font clustering
        font_levels = self._cluster_font_sizes(blocks)
        body_size = self.body_font_size()  # fallback

    # Mark heading candidates using confidence score
        for i, block in enumerate(blocks):
            prev_y = blocks[i -
                            1]["y0"] if i > 0 and blocks[i -
                                                         1]["page"] == block["page"] else None
            score = self._compute_heading_score(
                block, body_size, prev_y, repeated_texts, font_levels)
            block["heading_score"] = score
            block["is_heading_candidate"] = score >= 6  # threshold

    # Merge multi-line headings
        merged = self._merge_multiline_headings(blocks)

    # Merge paragraphs (but keep headings separate)
        paragraphs = self._merge_paragraphs(merged, body_size)

    # Now extract topics: iterate and create flat list with hierarchy hints
        topics = []
        current = None
        seen = set()

        for block in paragraphs:
            text = block["text"].strip()
            if not text:
                continue

            if block.get(
                    "is_heading",
                    False) or block.get(
                    "is_heading_candidate",
                    False):
                # It's a heading
                if text in seen:
                    continue
                seen.add(text)

                if current:
                    # Finalize previous topic
                    current["content"] = current["content"].strip()
                    if current["content"]:
                        topics.append(current)

                # Start new topic
                current = {
                    "topic": text, "page": block["page"], "content": "", "score": block.get(
                        "heading_score", 0), "indent": self._indentation_level(
                        block["x0"], block.get(
                            "page_width", 600)), "number_pattern": self._parse_number_pattern(text), }
            else:
                # Append to current topic content
                if current:
                    current["content"] += text + " "

        if current:
            current["content"] = current["content"].strip()
            if current["content"]:
                topics.append(current)

    # Fallback: if no topics found, create one
        if not topics:
            full_text = " ".join(b["text"] for b in blocks)
            topics.append({
                "topic": "Complete Document",
                "page": 1,
                "content": full_text,
                "score": 0,
                "indent": 0,
                "number_pattern": None,
            })

    # Build hierarchical tree
        tree = self._build_tree(topics)

    # Attach tables and images to the nearest preceding topic
    # (For simplicity, we attach them as extra metadata; full integration can be added)
    # We'll add a "tables" and "images" key to each topic node.
        self._attach_tables_and_images(tree)

        return tree

    def _attach_tables_and_images(self, tree: Dict, page_offset: int = 0):
        """Recursively attach tables/images based on page and y-position."""
        for topic, data in tree.items():
            page = data.get("page", 1)
            # Attach tables on same page that are after the topic's y position?
            # Simplified: we'll attach all tables/images on that page.
            tables = self._tables_by_page.get(page, [])
            images = self._images_by_page.get(page, [])
            if tables:
                data["tables"] = tables
            if images:
                data["images"] = images
            # Recursively process subtopics
            if "subtopics" in data and data["subtopics"]:
                self._attach_tables_and_images(data["subtopics"], page)

    # ------------------------------------------------------------------
    # Helper: body font size (fallback)
    # ------------------------------------------------------------------
    def body_font_size(self) -> float:
        """Return the most common font size."""
        blocks = self._get_blocks()
        if not blocks:
            return 12.0
        sizes = [b["size"] for b in blocks]
        return Counter(sizes).most_common(1)[0][0]

    # ------------------------------------------------------------------
    # Optional: flatten tree to list for backward compatibility
    # ------------------------------------------------------------------
    def flatten_tree(self, tree: Dict, parent: str = "") -> List[Dict]:
        """Flatten nested tree into a list of topics with hierarchy info."""
        result = []
        for topic, data in tree.items():
            entry = {
                "topic": topic,
                "page": data.get("page", 1),
                "content": data.get("content", ""),
                "parent": parent,
            }
            result.append(entry)
            if "subtopics" in data and data["subtopics"]:
                result.extend(
                    self.flatten_tree(
                        data["subtopics"],
                        parent=topic))
        return result
# from fastapi import HTTPException
# from sqlalchemy.orm import Session

# from models.student import Student
# from repositories.student_repository import StudentRepository


# class StudentService:

#     def __init__(self):
#         self.repository = StudentRepository()

#     def create_student(
#         self,
#         db: Session,
#         register_no: str,
#         name: str,
#         department: str,
#         year: int,
#         section: str,
#     ):
#         existing = self.repository.get_by_register_no(
#             db,
#             register_no,
#         )

#         if existing:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Register number already exists",
#             )

#         student = Student(
#             register_no=register_no,
#             name=name,
#             department=department,
#             year=year,
#             section=section,
#         )

#         return self.repository.create(db, student)

#     def get_students(self, db: Session):
#         return self.repository.get_all(db)


pass
pass
pass
pass
pass
pass



