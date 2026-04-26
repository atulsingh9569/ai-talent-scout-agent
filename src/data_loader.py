from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any, BinaryIO
from urllib.error import URLError
from urllib.request import urlopen

from src.resume_parser import parse_resume_file


def load_candidates(path: str | Path) -> list[dict[str, Any]]:
    candidate_path = Path(path)
    with candidate_path.open("r", encoding="utf-8") as file:
        raw_candidates = json.load(file)
    return normalize_candidates(raw_candidates)


def load_candidates_from_json_bytes(raw_bytes: bytes) -> list[dict[str, Any]]:
    payload = json.loads(raw_bytes.decode("utf-8"))
    return normalize_candidates(payload)


def load_candidates_from_csv_bytes(raw_bytes: bytes) -> list[dict[str, Any]]:
    text_stream = io.StringIO(raw_bytes.decode("utf-8"))
    reader = csv.DictReader(text_stream)
    candidates = []
    for row in reader:
        skills = _split_skills(row.get("skills", ""))
        candidates.append(
            {
                "name": row.get("name", "Unknown Candidate").strip() or "Unknown Candidate",
                "skills": skills,
                "experience": _safe_number(row.get("experience")),
                "location": row.get("location", "").strip(),
                "summary": row.get("summary", "").strip(),
                "preferred_roles": _split_skills(row.get("preferred_roles", "")),
                "availability": row.get("availability", "").strip() or "Open to opportunities",
            }
        )
    return normalize_candidates(candidates)


def load_candidates_from_resume_uploads(files: list[BinaryIO]) -> list[dict[str, Any]]:
    candidates = []
    for file in files:
        parsed_candidate = parse_resume_file(file.name, file.read())
        candidates.append(parsed_candidate)
    return normalize_candidates(candidates)


def load_candidates_from_api_url(api_url: str) -> list[dict[str, Any]]:
    try:
        with urlopen(api_url, timeout=10) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except URLError as error:
        raise ValueError(f"Unable to fetch candidates from API URL: {error}") from error

    if isinstance(payload, dict) and "candidates" in payload:
        payload = payload["candidates"]
    return normalize_candidates(payload)


def normalize_candidates(candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not isinstance(candidates, list):
        raise ValueError("Candidate dataset must be a list of candidate objects.")

    normalized = []
    for candidate in candidates:
        normalized.append(
            {
                "name": candidate.get("name", "Unknown Candidate"),
                "skills": _dedupe_preserve(candidate.get("skills", [])),
                "experience": _safe_number(candidate.get("experience")),
                "location": candidate.get("location", ""),
                "summary": candidate.get("summary", ""),
                "preferred_roles": _dedupe_preserve(candidate.get("preferred_roles", [])),
                "availability": candidate.get("availability", "Open to opportunities"),
                "source": candidate.get("source", "dataset"),
                "domain_expertise": _dedupe_preserve(candidate.get("domain_expertise", [])),
            }
        )
    return normalized


def _split_skills(value: str) -> list[str]:
    return _dedupe_preserve(
        [item.strip() for item in value.replace("|", ",").split(",") if item.strip()]
    )


def _dedupe_preserve(items: list[str]) -> list[str]:
    seen: set[str] = set()
    deduped = []
    for item in items:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            deduped.append(item)
    return deduped


def _safe_number(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0
