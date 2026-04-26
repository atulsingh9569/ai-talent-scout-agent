from __future__ import annotations

import re
from typing import Any

from src.skill_taxonomy import ROLE_KEYWORDS, canonical_skill_for_text


ROLE_PATTERNS = [
    r"looking for an? (?P<role>[A-Za-z\s\-\/]+?)(?: with|\.|,|$)",
    r"hiring an? (?P<role>[A-Za-z\s\-\/]+?)(?: with|\.|,|$)",
    r"seeking an? (?P<role>[A-Za-z\s\-\/]+?)(?: with|\.|,|$)",
]


def parse_job_description(job_description: str) -> dict[str, Any]:
    cleaned = job_description.strip()
    if not cleaned:
        raise ValueError("Job description cannot be empty.")

    lower_text = cleaned.lower()
    extracted_skills = canonical_skill_for_text(cleaned)

    experience_match = re.search(
        r"(\d+)\+?\s*(?:years|yrs)\s+(?:of\s+)?experience", lower_text
    )
    min_experience = int(experience_match.group(1)) if experience_match else None

    role = _extract_role(cleaned)

    return {
        "role": role,
        "required_skills": extracted_skills,
        "min_experience": min_experience,
        "original_text": cleaned,
    }


def _extract_role(job_description: str) -> str:
    for pattern in ROLE_PATTERNS:
        match = re.search(pattern, job_description, flags=re.IGNORECASE)
        if match:
            role = re.sub(r"\s+", " ", match.group("role")).strip(" .,-")
            return role.title()

    lower_text = job_description.lower()
    for role in ROLE_KEYWORDS:
        if role in lower_text:
            return role.title()

    return "Unknown Role"
