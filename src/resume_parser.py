from __future__ import annotations

import re
from io import BytesIO
from pathlib import Path
from typing import Any

from src.skill_taxonomy import canonical_skill_for_text

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    PdfReader = None

try:
    from docx import Document
except ImportError:  # pragma: no cover
    Document = None


def parse_resume_file(filename: str, raw_bytes: bytes) -> dict[str, Any]:
    suffix = Path(filename).suffix.lower()
    text = extract_text_from_file(suffix, raw_bytes)
    skills = canonical_skill_for_text(text)
    experience = infer_experience(text)
    name = infer_name(filename, text)

    preferred_roles = _infer_preferred_roles(text)
    availability = _infer_availability(text)
    summary = _build_summary(text)

    return {
        "name": name,
        "skills": skills,
        "experience": experience,
        "location": infer_location(text),
        "summary": summary,
        "preferred_roles": preferred_roles,
        "availability": availability,
        "source": f"resume:{suffix or 'text'}",
    }


def extract_text_from_file(suffix: str, raw_bytes: bytes) -> str:
    if suffix == ".pdf":
        return _extract_pdf_text(raw_bytes)
    if suffix == ".docx":
        return _extract_docx_text(raw_bytes)
    return raw_bytes.decode("utf-8", errors="ignore")


def infer_experience(text: str) -> float:
    matches = re.findall(r"(\d+)\+?\s*(?:years|yrs)", text.lower())
    if matches:
        return float(max(int(value) for value in matches))
    return 0.0


def infer_name(filename: str, text: str) -> str:
    first_line = next((line.strip() for line in text.splitlines() if line.strip()), "")
    if first_line and len(first_line.split()) <= 4 and not any(char.isdigit() for char in first_line):
        return first_line.title()
    return Path(filename).stem.replace("_", " ").replace("-", " ").title()


def infer_location(text: str) -> str:
    location_match = re.search(r"(location|based in)\s*[:\-]?\s*([A-Za-z\s,]+)", text, re.IGNORECASE)
    return location_match.group(2).strip() if location_match else ""


def _infer_preferred_roles(text: str) -> list[str]:
    lower_text = text.lower()
    roles = []
    for role in ["Machine Learning Engineer", "Python Developer", "Data Scientist", "Backend Engineer"]:
        if role.lower() in lower_text:
            roles.append(role)
    return roles


def _infer_availability(text: str) -> str:
    lower_text = text.lower()
    if "immediate joiner" in lower_text or "available immediately" in lower_text:
        return "Available immediately"
    if "open to opportunities" in lower_text or "open to work" in lower_text:
        return "Open to opportunities"
    return "Available for discussion"


def _build_summary(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return " ".join(lines[1:3])[:220] if len(lines) > 1 else text[:220]


def _extract_pdf_text(raw_bytes: bytes) -> str:
    if PdfReader is None:
        return ""
    reader = PdfReader(BytesIO(raw_bytes))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def _extract_docx_text(raw_bytes: bytes) -> str:
    if Document is None:
        return ""
    document = Document(BytesIO(raw_bytes))
    return "\n".join(paragraph.text for paragraph in document.paragraphs)
