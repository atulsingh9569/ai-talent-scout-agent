from __future__ import annotations

from typing import Any


INTEREST_SCORES = {"High": 0.9, "Medium": 0.5, "Low": 0.2}


def simulate_candidate_interest(
    candidate: dict[str, Any],
    parsed_jd: dict[str, Any],
    match_details: dict[str, Any],
    recruiter_preferences: dict[str, Any] | None = None,
) -> dict[str, Any]:
    recruiter_preferences = recruiter_preferences or {}
    role = parsed_jd.get("role", "the role")
    matched_skills = match_details.get("matched_skills", [])
    missing_skills = match_details.get("missing_skills", [])

    interest_level, rationale = _infer_interest_level(
        candidate, matched_skills, missing_skills, recruiter_preferences
    )
    conversation = _build_conversation(
        candidate, role, matched_skills, interest_level, recruiter_preferences
    )

    return {
        "interest_level": interest_level,
        "interest_score": INTEREST_SCORES[interest_level],
        "conversation": conversation,
        "interest_rationale": rationale,
    }


def generate_candidate_chat_reply(
    candidate: dict[str, Any],
    recruiter_message: str,
    parsed_jd: dict[str, Any],
) -> str:
    lower_message = recruiter_message.lower()
    role = parsed_jd.get("role", "the role")
    skills = ", ".join(candidate.get("skills", [])[:4]) or "relevant engineering skills"
    availability = candidate.get("availability", "available for discussion")

    if any(keyword in lower_message for keyword in ["salary", "compensation", "package"]):
        return (
            f"I'd be open to discussing compensation once I understand the scope for {role}. "
            f"My current focus is finding a role where my background in {skills} is used well."
        )
    if any(keyword in lower_message for keyword in ["location", "remote", "hybrid", "onsite"]):
        return (
            f"I'm currently based in {candidate.get('location', 'my current location')} and I'm {availability.lower()}. "
            "If the work model is flexible, I'd be happy to continue the conversation."
        )
    if any(keyword in lower_message for keyword in ["notice", "availability", "join"]):
        return f"My current availability is {availability.lower()}, so timing would depend on the final role fit."
    if any(keyword in lower_message for keyword in ["experience", "background", "project"]):
        return (
            f"My recent experience has been strongest around {skills}. "
            f"That's the part of my background I think would translate best into {role}."
        )
    return (
        f"Thanks for the update. The {role} opportunity still sounds relevant, especially where it overlaps with my experience in {skills}. "
        "I'd be glad to hear the next steps."
    )


def _infer_interest_level(
    candidate: dict[str, Any],
    matched_skills: list[str],
    missing_skills: list[str],
    recruiter_preferences: dict[str, Any],
) -> tuple[str, str]:
    has_relevant_depth = candidate.get("experience", 0) >= 2
    role_alignment = bool(candidate.get("preferred_roles"))
    availability_text = candidate.get("availability", "").lower()
    open_now = "open" in availability_text or "immediately" in availability_text
    outreach_tone = recruiter_preferences.get("outreach_tone", "Warm")

    if len(matched_skills) >= max(2, len(matched_skills) + len(missing_skills) - 1) and (
        has_relevant_depth or open_now
    ):
        return "High", f"Strong alignment, good availability signals, and a {outreach_tone.lower()} outreach fit."
    if matched_skills or role_alignment:
        return "Medium", "Partial alignment exists, but the profile would benefit from deeper validation."
    return "Low", "Limited alignment and weak readiness signals for immediate outreach."


def _build_conversation(
    candidate: dict[str, Any],
    role: str,
    matched_skills: list[str],
    interest_level: str,
    recruiter_preferences: dict[str, Any],
) -> list[dict[str, str]]:
    highlighted_skill = matched_skills[0] if matched_skills else "your background"
    tone = recruiter_preferences.get("outreach_tone", "Warm")
    hiring_priority = recruiter_preferences.get("hiring_priority", "Balanced")

    recruiter_message = (
        f"Hi {candidate['name']}, I'm reaching out about a {role} opportunity. "
        f"Your experience with {highlighted_skill} stood out, and the team is prioritizing a {hiring_priority.lower()} profile. "
        f"My outreach style today is {tone.lower()} and concise. Would you be open to a quick conversation?"
    )

    if interest_level == "High":
        candidate_message = (
            f"Yes, this role sounds aligned with my recent work. I'm currently {candidate.get('availability', 'open to discussions').lower()} "
            "and would be happy to explore the opportunity."
        )
    elif interest_level == "Medium":
        candidate_message = (
            "I'm open to hearing more about the role, especially the team scope, tech stack, and growth path."
        )
    else:
        candidate_message = (
            "Thanks for the note. I'm not actively pursuing a switch right now, but I'd be open to staying in touch."
        )

    follow_up = (
        f"Great, I'll share a short overview of the role expectations, required skills, and next steps for {role}."
        if interest_level != "Low"
        else "Understood. I'll keep this opportunity on record in case the timing changes."
    )

    return [
        {"speaker": "AI Recruiter", "message": recruiter_message},
        {"speaker": candidate["name"], "message": candidate_message},
        {"speaker": "AI Recruiter", "message": follow_up},
    ]
