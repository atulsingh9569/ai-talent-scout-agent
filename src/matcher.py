from __future__ import annotations

from difflib import SequenceMatcher
from typing import Any

from src.skill_taxonomy import expand_skill, find_canonical_skill, normalize_text


def score_candidate_match(
    candidate: dict[str, Any],
    parsed_jd: dict[str, Any],
    recruiter_preferences: dict[str, Any] | None = None,
) -> dict[str, Any]:
    recruiter_preferences = recruiter_preferences or {}
    required_skills = parsed_jd.get("required_skills", [])
    candidate_skills = candidate.get("skills", [])

    matched_skills: list[str] = []
    matched_details: list[dict[str, str]] = []
    missing_skills: list[str] = []

    for required_skill in required_skills:
        matched_candidate_skill = _find_best_skill_match(required_skill, candidate_skills)
        if matched_candidate_skill:
            matched_skills.append(required_skill)
            matched_details.append(
                {
                    "required_skill": required_skill,
                    "candidate_skill": matched_candidate_skill,
                    "match_type": _classify_match_type(required_skill, matched_candidate_skill),
                }
            )
        else:
            missing_skills.append(required_skill)

    skill_score = len(matched_skills) / len(required_skills) if required_skills else 0.0

    experience_requirement = parsed_jd.get("min_experience")
    experience_score = _experience_score(candidate.get("experience", 0), experience_requirement)
    preference_score = _preference_score(candidate, recruiter_preferences)
    semantic_score = _semantic_score(parsed_jd, candidate)
    domain_score = _domain_score(parsed_jd, candidate, recruiter_preferences)

    if experience_requirement is None:
        match_score = (
            (0.45 * skill_score)
            + (0.25 * semantic_score)
            + (0.15 * domain_score)
            + (0.15 * preference_score)
        )
    else:
        match_score = (
            (0.4 * skill_score)
            + (0.2 * semantic_score)
            + (0.15 * experience_score)
            + (0.15 * domain_score)
            + (0.1 * preference_score)
        )

    return {
        "match_score": round(match_score, 2),
        "matched_skills": matched_skills,
        "matched_details": matched_details,
        "missing_skills": missing_skills,
        "experience_score": round(experience_score, 2),
        "preference_score": round(preference_score, 2),
        "semantic_score": round(semantic_score, 2),
        "domain_score": round(domain_score, 2),
    }


def _find_best_skill_match(required_skill: str, candidate_skills: list[str]) -> str | None:
    required_normalized = normalize_text(required_skill)
    required_aliases = expand_skill(required_skill)

    for candidate_skill in candidate_skills:
        candidate_normalized = normalize_text(candidate_skill)
        candidate_canonical = find_canonical_skill(candidate_skill)
        if candidate_normalized == required_normalized:
            return candidate_skill
        if candidate_normalized in required_aliases:
            return candidate_skill
        if candidate_canonical and candidate_canonical == find_canonical_skill(required_skill):
            return candidate_skill
        similarity = SequenceMatcher(None, required_normalized, candidate_normalized).ratio()
        if similarity >= 0.78:
            return candidate_skill
    return None


def _classify_match_type(required_skill: str, candidate_skill: str) -> str:
    if normalize_text(required_skill) == normalize_text(candidate_skill):
        return "direct"
    if find_canonical_skill(required_skill) == find_canonical_skill(candidate_skill):
        return "semantic"
    return "similar"


def _experience_score(candidate_experience: int | float, required_experience: int | None) -> float:
    if required_experience is None:
        return 1.0
    if candidate_experience >= required_experience:
        return 1.0
    if required_experience == 0:
        return 1.0
    return max(candidate_experience / required_experience, 0.0)


def _preference_score(
    candidate: dict[str, Any], recruiter_preferences: dict[str, Any]
) -> float:
    preferred_skills = recruiter_preferences.get("preferred_skills", [])
    preferred_location = recruiter_preferences.get("preferred_location", "")

    score = 0.5
    if preferred_skills:
        overlap = 0
        for preferred_skill in preferred_skills:
            if _find_best_skill_match(preferred_skill, candidate.get("skills", [])):
                overlap += 1
        score += 0.3 * (overlap / len(preferred_skills))

    if preferred_location:
        candidate_location = normalize_text(candidate.get("location", ""))
        if normalize_text(preferred_location) and normalize_text(preferred_location) in candidate_location:
            score += 0.2

    return min(score, 1.0)


def _semantic_score(parsed_jd: dict[str, Any], candidate: dict[str, Any]) -> float:
    jd_tokens = _collect_semantic_tokens(
        parsed_jd.get("required_skills", []) + [parsed_jd.get("role", "")]
    )
    candidate_tokens = _collect_semantic_tokens(
        candidate.get("skills", [])
        + candidate.get("preferred_roles", [])
        + [candidate.get("summary", "")]
    )
    if not jd_tokens or not candidate_tokens:
        return 0.0
    overlap = jd_tokens.intersection(candidate_tokens)
    return len(overlap) / len(jd_tokens)


def _domain_score(
    parsed_jd: dict[str, Any],
    candidate: dict[str, Any],
    recruiter_preferences: dict[str, Any],
) -> float:
    domain_terms = _collect_semantic_tokens(
        recruiter_preferences.get("preferred_domains", [])
        + parsed_jd.get("required_skills", [])
        + [parsed_jd.get("role", "")]
    )
    candidate_terms = _collect_semantic_tokens(
        candidate.get("domain_expertise", [])
        + candidate.get("preferred_roles", [])
        + [candidate.get("summary", "")]
    )
    if not domain_terms or not candidate_terms:
        return 0.5
    overlap = domain_terms.intersection(candidate_terms)
    return max(0.5, len(overlap) / len(domain_terms))


def _collect_semantic_tokens(items: list[str]) -> set[str]:
    tokens: set[str] = set()
    for item in items:
        normalized = normalize_text(item)
        if not normalized:
            continue
        tokens.update(part for part in normalized.split() if len(part) > 2)
        canonical = find_canonical_skill(item)
        if canonical:
            tokens.add(normalize_text(canonical))
            tokens.update(expand_skill(canonical))
    return {token.strip() for token in tokens if token.strip()}
