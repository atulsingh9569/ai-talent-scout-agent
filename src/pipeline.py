from __future__ import annotations

from pathlib import Path
from typing import Any

from src.data_loader import load_candidates
from src.engagement import simulate_candidate_interest
from src.jd_parser import parse_job_description
from src.matcher import score_candidate_match
from src.memory import get_feedback_signal
from src.scoring import calculate_final_score


def run_talent_scouting_pipeline(
    job_description: str,
    candidate_file: str | Path | None = None,
    candidates: list[dict[str, Any]] | None = None,
    recruiter_preferences: dict[str, Any] | None = None,
    scoring_weights: dict[str, float] | None = None,
    memory: dict[str, Any] | None = None,
) -> dict[str, Any]:
    parsed_jd = parse_job_description(job_description)
    recruiter_preferences = recruiter_preferences or {}
    scoring_weights = scoring_weights or {"match": 0.6, "interest": 0.4}
    memory = memory or {"feedback": []}

    if candidates is None:
        if candidate_file is None:
            raise ValueError("Either candidate_file or candidates must be provided.")
        candidates = load_candidates(candidate_file)

    ranked_candidates = []
    for candidate in candidates:
        match_details = score_candidate_match(candidate, parsed_jd, recruiter_preferences)
        interest_details = simulate_candidate_interest(
            candidate, parsed_jd, match_details, recruiter_preferences
        )
        final_score = calculate_final_score(
            match_details["match_score"],
            interest_details["interest_score"],
            scoring_weights,
        )
        feedback_signal = get_feedback_signal(memory, candidate["name"])
        final_score = round(max(0.0, min(1.0, final_score + feedback_signal)), 2)

        explanation = _build_explanation(
            candidate_name=candidate["name"],
            match_details=match_details,
            interest_level=interest_details["interest_level"],
            parsed_jd=parsed_jd,
            interest_rationale=interest_details["interest_rationale"],
        )

        ranked_candidates.append(
            {
                "name": candidate["name"],
                "match_score": match_details["match_score"],
                "interest_score": interest_details["interest_score"],
                "final_score": final_score,
                "experience_score": match_details["experience_score"],
                "preference_score": match_details["preference_score"],
                "semantic_score": match_details["semantic_score"],
                "domain_score": match_details["domain_score"],
                "feedback_signal": round(feedback_signal, 2),
                "matched_skills": match_details["matched_skills"],
                "matched_details": match_details["matched_details"],
                "missing_skills": match_details["missing_skills"],
                "interest_level": interest_details["interest_level"],
                "experience": candidate["experience"],
                "location": candidate.get("location", ""),
                "summary": candidate.get("summary", ""),
                "preferred_roles": candidate.get("preferred_roles", []),
                "availability": candidate.get("availability", ""),
                "source": candidate.get("source", "dataset"),
                "conversation": interest_details["conversation"],
                "explanation": explanation,
            }
        )

    ranked_candidates.sort(key=lambda item: item["final_score"], reverse=True)

    return {
        "parsed_jd": parsed_jd,
        "ranked_candidates": ranked_candidates,
    }


def _build_explanation(
    candidate_name: str,
    match_details: dict[str, Any],
    interest_level: str,
    parsed_jd: dict[str, Any],
    interest_rationale: str,
) -> str:
    role = parsed_jd.get("role", "the role")
    matched = match_details.get("matched_details", [])
    missing = match_details.get("missing_skills", [])

    if matched:
        skill_summary = "Matched signals: " + ", ".join(
            f"{item['required_skill']} via {item['candidate_skill']} ({item['match_type']})"
            for item in matched
        )
        skill_summary += "."
    else:
        skill_summary = "No direct or semantic skill overlap found."

    if missing:
        gap_summary = f" Missing skills: {', '.join(missing)}."
    else:
        gap_summary = " No major skill gaps detected."

    return (
        f"{candidate_name} shows {interest_level.lower()} interest in {role}. "
        f"{skill_summary}{gap_summary} {interest_rationale}"
    )
