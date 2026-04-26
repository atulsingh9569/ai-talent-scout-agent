from __future__ import annotations

import re


SKILL_GROUPS: dict[str, set[str]] = {
    "Python": {"python", "py"},
    "Machine Learning": {"machine learning", "ml", "predictive modeling"},
    "SQL": {"sql", "postgresql", "mysql", "sqlite", "relational database"},
    "AWS": {"aws", "amazon web services", "ec2", "s3", "lambda"},
    "Pandas": {"pandas", "dataframe", "data analysis"},
    "Scikit-learn": {"scikit-learn", "sklearn"},
    "TensorFlow": {"tensorflow", "keras"},
    "NLP": {"nlp", "natural language processing", "text analytics"},
    "Deep Learning": {"deep learning", "neural network", "neural networks"},
    "FastAPI": {"fastapi", "rest api", "api development"},
    "Docker": {"docker", "containerization", "containers"},
    "Data Engineering": {"data engineering", "etl", "pipeline orchestration"},
    "Java": {"java"},
    "Spring": {"spring", "spring boot"},
    "React": {"react", "reactjs"},
    "Node.js": {"node.js", "nodejs", "node"},
    "MongoDB": {"mongodb", "nosql"},
    "Communication": {"communication", "stakeholder management", "presentation"},
}

ROLE_KEYWORDS = [
    "python developer",
    "machine learning engineer",
    "data scientist",
    "backend engineer",
    "software engineer",
    "full stack developer",
    "frontend developer",
    "data engineer",
]


def canonical_skill_for_text(text: str) -> list[str]:
    normalized_text = normalize_text(text)
    matches = []
    for skill, aliases in SKILL_GROUPS.items():
        if any(alias in normalized_text for alias in aliases):
            matches.append(skill)
    return matches


def expand_skill(skill: str) -> set[str]:
    canonical = find_canonical_skill(skill)
    if canonical:
        return SKILL_GROUPS[canonical]
    return {normalize_text(skill)}


def find_canonical_skill(skill: str) -> str | None:
    normalized_skill = normalize_text(skill)
    for canonical, aliases in SKILL_GROUPS.items():
        if normalized_skill == normalize_text(canonical) or normalized_skill in aliases:
            return canonical
    return None


def infer_related_skills(skills: list[str]) -> list[str]:
    related = []
    for skill in skills:
        canonical = find_canonical_skill(skill) or skill
        if canonical not in related:
            related.append(canonical)
    return related


def normalize_text(text: str) -> str:
    lowered = text.lower()
    lowered = re.sub(r"[^a-z0-9\+\.\#\s]", " ", lowered)
    return re.sub(r"\s+", " ", lowered).strip()
