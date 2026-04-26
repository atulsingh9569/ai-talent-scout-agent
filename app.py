from __future__ import annotations

from pathlib import Path

import streamlit as st

from src.data_loader import (
    load_candidates,
    load_candidates_from_api_url,
    load_candidates_from_csv_bytes,
    load_candidates_from_json_bytes,
    load_candidates_from_resume_uploads,
)
from src.engagement import generate_candidate_chat_reply
from src.memory import append_feedback, load_memory, save_memory
from src.pipeline import run_talent_scouting_pipeline


BASE_DIR = Path(__file__).resolve().parent
CANDIDATE_FILE = BASE_DIR / "data" / "candidates.json"
MEMORY_FILE = BASE_DIR / "data" / "recruiter_memory.json"
DEFAULT_JD = (
    "Looking for a Python developer with experience in Machine Learning, SQL, and cloud deployment. "
    "Minimum 2 years experience."
)


def _format_items(items: list[str], empty_text: str) -> str:
    return ", ".join(items) if items else empty_text


def _resolve_candidates(source_mode: str, dataset_file, resume_files, api_url: str) -> list[dict]:
    if source_mode == "Upload JSON" and dataset_file is not None:
        return load_candidates_from_json_bytes(dataset_file.getvalue())
    if source_mode == "Upload JSON":
        raise ValueError("Please upload a JSON candidate dataset.")
    if source_mode == "Upload CSV" and dataset_file is not None:
        return load_candidates_from_csv_bytes(dataset_file.getvalue())
    if source_mode == "Upload CSV":
        raise ValueError("Please upload a CSV candidate dataset.")
    if source_mode == "Upload Resumes" and resume_files:
        return load_candidates_from_resume_uploads(resume_files)
    if source_mode == "Upload Resumes":
        raise ValueError("Please upload at least one resume file.")
    if source_mode == "API Endpoint" and api_url.strip():
        return load_candidates_from_api_url(api_url.strip())
    if source_mode == "API Endpoint":
        raise ValueError("Please provide a candidate API endpoint URL.")
    return load_candidates(CANDIDATE_FILE)


def _inject_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(16, 185, 129, 0.14), transparent 28%),
                radial-gradient(circle at top right, rgba(59, 130, 246, 0.16), transparent 26%),
                linear-gradient(180deg, #f7fafc 0%, #eef4ff 100%);
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 100% !important;
            padding-left: 2rem;
            padding-right: 2rem;
        }
        .hero-card {
            padding: 1.6rem 1.8rem;
            border-radius: 24px;
            background: linear-gradient(135deg, #0f172a 0%, #14213d 55%, #1d4ed8 100%);
            color: #f8fafc;
            box-shadow: 0 24px 80px rgba(15, 23, 42, 0.18);
            margin-bottom: 1rem;
        }
        .hero-eyebrow {
            text-transform: uppercase;
            letter-spacing: 0.16em;
            font-size: 0.76rem;
            color: rgba(191, 219, 254, 0.9);
            margin-bottom: 0.75rem;
        }
        .hero-title {
            font-size: 2.2rem;
            line-height: 1.05;
            font-weight: 700;
            margin: 0;
        }
        .hero-copy {
            max-width: 780px;
            margin-top: 0.9rem;
            color: rgba(226, 232, 240, 0.92);
            font-size: 1rem;
        }
        .glass-panel {
            background: rgba(255, 255, 255, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.18);
            backdrop-filter: blur(12px);
            border-radius: 22px;
            padding: 1rem 1.1rem;
            box-shadow: 0 18px 55px rgba(15, 23, 42, 0.08);
            margin-bottom: 1rem;
        }
        .mini-stat {
            border-radius: 20px;
            padding: 1rem 1.1rem;
            background: linear-gradient(180deg, rgba(255,255,255,0.96), rgba(241,245,249,0.92));
            border: 1px solid rgba(148, 163, 184, 0.15);
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.07);
        }
        .mini-stat-label {
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #64748b;
            margin-bottom: 0.4rem;
        }
        .mini-stat-value {
            font-size: 1.8rem;
            font-weight: 700;
            color: #0f172a;
        }
        .candidate-card {
            border-radius: 22px;
            padding: 1rem 1.1rem;
            background: linear-gradient(180deg, rgba(255,255,255,0.96), rgba(248,250,252,0.94));
            border: 1px solid rgba(203, 213, 225, 0.65);
            box-shadow: 0 16px 42px rgba(15, 23, 42, 0.08);
            margin-bottom: 0.75rem;
        }
        .candidate-topline {
            display: flex;
            justify-content: space-between;
            gap: 1rem;
            align-items: center;
            margin-bottom: 0.55rem;
        }
        .candidate-name {
            font-size: 1.15rem;
            font-weight: 700;
            color: #0f172a;
        }
        .score-pill {
            background: linear-gradient(135deg, #0f766e, #14b8a6);
            color: #f8fafc;
            border-radius: 999px;
            padding: 0.35rem 0.8rem;
            font-size: 0.82rem;
            font-weight: 700;
            white-space: nowrap;
        }
        .candidate-meta {
            color: #475569;
            font-size: 0.92rem;
            margin-bottom: 0.4rem;
        }
        .tag-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            margin-top: 0.65rem;
        }
        .tag {
            background: #e2e8f0;
            color: #0f172a;
            border-radius: 999px;
            padding: 0.28rem 0.68rem;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .tag.good {
            background: #dcfce7;
            color: #166534;
        }
        .tag.warn {
            background: #fef3c7;
            color: #92400e;
        }
        .section-kicker {
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            color: #2563eb;
            margin-bottom: 0.15rem;
        }
        .step-card {
            background: rgba(255, 255, 255, 0.82);
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 20px;
            padding: 1rem 1.1rem;
            box-shadow: 0 12px 34px rgba(15, 23, 42, 0.07);
            margin-bottom: 1rem;
        }
        .step-title {
            font-size: 1rem;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 0.2rem;
        }
        .step-copy {
            font-size: 0.92rem;
            color: #475569;
            line-height: 1.45;
        }
        .empty-state {
            background: linear-gradient(180deg, rgba(255,255,255,0.92), rgba(239,246,255,0.85));
            border: 1px dashed rgba(59, 130, 246, 0.35);
            border-radius: 24px;
            padding: 1.4rem 1.5rem;
            color: #0f172a;
            margin-top: 1rem;
        }
        .empty-state h3 {
            margin: 0 0 0.45rem 0;
            font-size: 1.2rem;
        }
        .empty-state p {
            margin: 0.2rem 0;
            color: #475569;
        }
        .results-note {
            font-size: 0.9rem;
            color: #475569;
            margin-top: 0.2rem;
            margin-bottom: 0.8rem;
        }
        .panel-card {
            background: rgba(255, 255, 255, 0.76);
            border: 1px solid rgba(148, 163, 184, 0.18);
            backdrop-filter: blur(12px);
            border-radius: 22px;
            padding: 1rem 1.1rem;
            box-shadow: 0 18px 55px rgba(15, 23, 42, 0.08);
            margin-bottom: 1rem;
        }
        .detail-card {
            background: rgba(255, 255, 255, 0.88);
            border: 1px solid rgba(203, 213, 225, 0.85);
            border-radius: 18px;
            padding: 0.95rem 1rem;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.06);
            margin-bottom: 0.9rem;
        }
        .detail-title {
            font-size: 0.88rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #2563eb;
            margin-bottom: 0.55rem;
            font-weight: 700;
        }
        .detail-body {
            color: #0f172a;
            font-size: 0.96rem;
            line-height: 1.5;
        }
        .score-grid-note {
            color: #64748b;
            font-size: 0.88rem;
            margin-top: -0.2rem;
            margin-bottom: 0.65rem;
        }
        .score-card {
            background: rgba(255, 255, 255, 0.92);
            border: 1px solid rgba(203, 213, 225, 0.8);
            border-radius: 18px;
            padding: 0.95rem 1rem;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05);
            margin-bottom: 0.85rem;
        }
        .score-label {
            font-size: 0.76rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #64748b;
            margin-bottom: 0.35rem;
            font-weight: 700;
        }
        .score-value {
            font-size: 2rem;
            line-height: 1;
            color: #0f172a;
            font-weight: 700;
        }
        .score-subtle {
            font-size: 0.9rem;
            color: #475569;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_mini_stat(label: str, value: str) -> None:
    st.markdown(
        f"""
        <div class="mini-stat">
            <div class="mini-stat-label">{label}</div>
            <div class="mini-stat-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_candidate_preview(candidate: dict, rank: int) -> None:
    matched = candidate.get("matched_skills", [])[:4]
    missing = candidate.get("missing_skills", [])[:3]
    matched_tags = "".join(f'<span class="tag good">{skill}</span>' for skill in matched)
    missing_tags = "".join(f'<span class="tag warn">{skill}</span>' for skill in missing)
    st.markdown(
        f"""
        <div class="candidate-card">
            <div class="candidate-topline">
                <div class="candidate-name">#{rank} {candidate['name']}</div>
                <div class="score-pill">Final {candidate['final_score']}</div>
            </div>
            <div class="candidate-meta">{candidate['location'] or 'Location unknown'} | {candidate['experience']} yrs | {candidate['interest_level']} interest</div>
            <div class="candidate-meta">{candidate['summary'] or 'No summary available'}</div>
            <div class="tag-row">{matched_tags or '<span class="tag">No matched skills yet</span>'}</div>
            <div class="tag-row">{missing_tags}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_step(title: str, copy: str) -> None:
    st.markdown(
        f"""
        <div class="step-card">
            <div class="step-title">{title}</div>
            <div class="step-copy">{copy}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_detail_block(title: str, body: str) -> None:
    st.markdown(
        f"""
        <div class="detail-card">
            <div class="detail-title">{title}</div>
            <div class="detail-body">{body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_score_card(label: str, value: str, subtle: str | None = None) -> None:
    subtle_html = f'<div class="score-subtle">{subtle}</div>' if subtle else ""
    st.markdown(
        f"""
        <div class="score-card">
            <div class="score-label">{label}</div>
            <div class="score-value">{value}</div>
            {subtle_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


st.set_page_config(
    page_title="AI-Powered Talent Scouting Agent",
    page_icon="AI",
    layout="wide",
)
_inject_styles()

memory = load_memory(MEMORY_FILE)
stored_preferences = memory.get("preferences", {})

st.markdown(
    """
    <div class="hero-card">
        <div class="hero-eyebrow">AI Recruitment Workflow</div>
        <h1 class="hero-title">AI-Powered Talent Scouting & Engagement Agent</h1>
        <div class="hero-copy">
            Upload or use built-in candidate data, parse a job description, score the strongest matches, and review a recruiter-ready shortlist with clear explanations.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Recruiter Controls")
    st.caption("Set the candidate source, recruiter preferences, and scoring mix before running the analysis.")
    source_mode = st.radio(
        "1. Candidate Source",
        ["Seed Dataset", "Upload JSON", "Upload CSV", "Upload Resumes", "API Endpoint"],
    )
    if source_mode == "Seed Dataset":
        api_url = ""
    else:
        api_url = ""

    dataset_file = None
    resume_files = []
    if source_mode in {"Upload JSON", "Upload CSV"}:
        dataset_file = st.file_uploader(
            "Upload candidate dataset",
            type=["json", "csv"],
            accept_multiple_files=False,
        )
    elif source_mode == "Upload Resumes":
        resume_files = st.file_uploader(
            "Upload resumes",
            type=["pdf", "docx", "txt"],
            accept_multiple_files=True,
        )
    elif source_mode == "API Endpoint":
        api_url = st.text_input(
            "Candidate API URL",
            placeholder="https://example.com/candidates.json",
            help="Endpoint should return a JSON array of candidates or an object with a 'candidates' field.",
        )

    st.markdown("---")
    preferred_skills_input = st.text_input(
        "2. Preferred Skills",
        value=", ".join(stored_preferences.get("preferred_skills", ["Python", "Machine Learning"])),
        help="Comma-separated skills to prioritize in ranking.",
    )
    preferred_location = st.text_input(
        "Preferred Location",
        value=stored_preferences.get("preferred_location", "India"),
    )
    outreach_tone = st.selectbox(
        "Outreach Tone",
        ["Warm", "Direct", "Consultative"],
        index=["Warm", "Direct", "Consultative"].index(
            stored_preferences.get("outreach_tone", "Warm")
        ),
    )
    hiring_priority = st.selectbox(
        "Hiring Priority",
        ["Balanced", "Skill-heavy", "High-interest"],
        index=["Balanced", "Skill-heavy", "High-interest"].index(
            stored_preferences.get("hiring_priority", "Balanced")
        ),
    )
    preferred_domains_input = st.text_input(
        "Domain Expertise Focus",
        value=", ".join(stored_preferences.get("preferred_domains", ["AI", "Cloud", "Data"])),
        help="Optional domain keywords such as AI, fintech, healthcare, cloud, or analytics.",
    )

    st.markdown("---")
    match_weight = st.slider(
        "3. Match Score Weight",
        min_value=0.1,
        max_value=0.9,
        value=0.6,
        step=0.05,
        help="Higher values prioritize skill and experience alignment over candidate interest.",
    )
    interest_weight = round(1.0 - match_weight, 2)
    st.caption(f"Interest score weight auto-adjusts to {interest_weight:.2f}")

    if st.button("Save Recruiter Preferences"):
        updated_preferences = {
            "preferred_skills": [item.strip() for item in preferred_skills_input.split(",") if item.strip()],
            "preferred_location": preferred_location.strip(),
            "outreach_tone": outreach_tone,
            "hiring_priority": hiring_priority,
            "preferred_domains": [item.strip() for item in preferred_domains_input.split(",") if item.strip()],
        }
        memory["preferences"] = updated_preferences
        save_memory(MEMORY_FILE, memory)
        st.success("Recruiter preferences saved.")

control_col, insight_col = st.columns([1.2, 0.8], gap="large")

with control_col:
    st.markdown('<div class="section-kicker">Step 1</div>', unsafe_allow_html=True)
    st.markdown("### Define The Role")
    with st.container(border=True):
        st.caption("Paste the job description you want the agent to evaluate against the candidate pool.")
        job_description = st.text_area(
            "Job Description",
            value=DEFAULT_JD,
            height=220,
            placeholder="Paste the job description here...",
            label_visibility="visible",
        )
        run_pipeline = st.button("Process Candidates", type="primary", use_container_width=True)

with insight_col:
    st.markdown('<div class="section-kicker">Step 2</div>', unsafe_allow_html=True)
    st.markdown("### Review Current Settings")
    with st.container(border=True):
        _render_step("Candidate source", f"{source_mode}. Use this to choose whether the app reads the built-in dataset, a JSON or CSV export, or uploaded resumes.")
        _render_step("Ranking focus", f"Preferred skills: {_format_items([item.strip() for item in preferred_skills_input.split(',') if item.strip()], 'None')}. Preferred location: {preferred_location or 'Not specified'}.")
        _render_step("Domain and engagement", f"Domains: {_format_items([item.strip() for item in preferred_domains_input.split(',') if item.strip()], 'None')}. Outreach tone: {outreach_tone}. Hiring priority: {hiring_priority}. Scoring mix: {match_weight:.2f} match / {interest_weight:.2f} interest.")

if run_pipeline:
    recruiter_preferences = {
        "preferred_skills": [item.strip() for item in preferred_skills_input.split(",") if item.strip()],
        "preferred_location": preferred_location.strip(),
        "outreach_tone": outreach_tone,
        "hiring_priority": hiring_priority,
        "preferred_domains": [item.strip() for item in preferred_domains_input.split(",") if item.strip()],
    }
    scoring_weights = {"match": match_weight, "interest": interest_weight}

    try:
        candidates = _resolve_candidates(source_mode, dataset_file, resume_files, api_url)
        results = run_talent_scouting_pipeline(
            job_description,
            candidates=candidates,
            recruiter_preferences=recruiter_preferences,
            scoring_weights=scoring_weights,
            memory=memory,
        )
    except ValueError as error:
        st.error(str(error))
    except FileNotFoundError:
        st.error("Candidate dataset could not be found.")
    else:
        st.session_state["latest_results"] = results["ranked_candidates"]
        st.session_state["latest_jd"] = results["parsed_jd"]

if "latest_results" in st.session_state and "latest_jd" in st.session_state:
    parsed_jd = st.session_state["latest_jd"]
    ranked_candidates = st.session_state["latest_results"]

    filtered_panel, overview_panel = st.columns([1.15, 0.85], gap="large")

    with filtered_panel:
        st.markdown('<div class="section-kicker">Step 3</div>', unsafe_allow_html=True)
        st.markdown("### Parsed Role Summary")
        with st.container(border=True):
            _render_step("Role detected", parsed_jd["role"])
            _render_step(
                "Required skills detected",
                _format_items(parsed_jd["required_skills"], "No explicit skills found"),
            )
            _render_step(
                "Minimum experience",
                (
                    f"{parsed_jd['min_experience']} years"
                    if parsed_jd["min_experience"] is not None
                    else "Not specified in the job description"
                ),
            )

    with overview_panel:
        st.markdown('<div class="section-kicker">Step 4</div>', unsafe_allow_html=True)
        st.markdown("### Candidate Pool Snapshot")
        total_candidates = len(ranked_candidates)
        immediate_candidates = sum(
            1 for candidate in ranked_candidates if "immediately" in candidate["availability"].lower()
        )
        high_interest = sum(1 for candidate in ranked_candidates if candidate["interest_level"] == "High")
        c1, c2, c3 = st.columns(3)
        with c1:
            _render_mini_stat("Candidates", str(total_candidates))
        with c2:
            _render_mini_stat("High Interest", str(high_interest))
        with c3:
            _render_mini_stat("Immediate", str(immediate_candidates))

    st.markdown("### Filter The Ranked Results")
    st.markdown(
        '<div class="results-note">Use these filters to narrow the shortlist by score threshold, interest level, or location before reviewing the candidate cards.</div>',
        unsafe_allow_html=True,
    )
    filter_col1, filter_col2, filter_col3 = st.columns([1, 1, 1.2], gap="medium")
    min_score = filter_col1.slider("Minimum final score", 0.0, 1.0, 0.35, 0.05)
    allowed_interest = filter_col2.multiselect(
        "Interest filter",
        ["High", "Medium", "Low"],
        default=["High", "Medium", "Low"],
    )
    location_query = filter_col3.text_input("Location contains", placeholder="e.g. Bengaluru")

    filtered_candidates = []
    for candidate in ranked_candidates:
        if candidate["final_score"] < min_score:
            continue
        if candidate["interest_level"] not in allowed_interest:
            continue
        if location_query and location_query.lower() not in candidate["location"].lower():
            continue
        filtered_candidates.append(candidate)

    top_candidate = filtered_candidates[0] if filtered_candidates else None
    if top_candidate:
        st.markdown('<div class="section-kicker">Top Recommendation</div>', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="hero-card" style="margin-top:0.3rem; padding:1.3rem 1.5rem;">
                <div class="hero-eyebrow">Best Current Fit</div>
                <h2 class="hero-title" style="font-size:1.65rem;">{top_candidate['name']}</h2>
                <div class="hero-copy">
                    {top_candidate['summary']}<br><br>
                    Final Score: <strong>{top_candidate['final_score']}</strong> |
                    Match Score: <strong>{top_candidate['match_score']}</strong> |
                    Interest: <strong>{top_candidate['interest_level']}</strong>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    tab_overview, tab_shortlist, tab_compare, tab_chat, tab_memory, tab_json = st.tabs(
        ["Overview", "Detailed Shortlist", "Compare Candidates", "Candidate Chat", "Recruiter Memory", "JSON Output"]
    )

    with tab_overview:
        st.markdown("### Shortlist Preview")
        st.caption("Quick visual scan of the top candidates after your current filters are applied.")
        preview_cols = st.columns(3, gap="medium")
        for idx, candidate in enumerate(filtered_candidates[:6]):
            with preview_cols[idx % 3]:
                _render_candidate_preview(candidate, idx + 1)

    with tab_shortlist:
        st.markdown("### Detailed Candidate Review")
        st.caption("Open each candidate to inspect score breakdown, matched skills, skill gaps, and outreach simulation.")
        if not filtered_candidates:
            st.info("No candidates match the current filters.")

        for index, candidate in enumerate(filtered_candidates, start=1):
            with st.expander(
                f"#{index} {candidate['name']} | Final Score: {candidate['final_score']}",
                expanded=index == 1,
            ):
                st.caption(
                    f"{candidate['location'] or 'Location not provided'} | {candidate['experience']} years experience | {candidate['availability'] or 'Availability not provided'}"
                )

                metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4, gap="medium")
                with metric_col1:
                    _render_score_card("Match Score", f"{candidate['match_score']:.2f}")
                with metric_col2:
                    _render_score_card("Interest Score", f"{candidate['interest_score']:.2f}")
                with metric_col3:
                    _render_score_card("Interest Level", candidate["interest_level"])
                with metric_col4:
                    _render_score_card("Experience", f"{candidate['experience']:.1f} yrs")

                st.markdown(
                    '<div class="score-grid-note">Supporting signals used in the ranking model.</div>',
                    unsafe_allow_html=True,
                )
                score_row_1, score_row_2, score_row_3 = st.columns(3, gap="medium")
                with score_row_1:
                    _render_score_card("Semantic Score", f"{candidate['semantic_score']:.2f}")
                with score_row_2:
                    _render_score_card("Domain Score", f"{candidate['domain_score']:.2f}")
                with score_row_3:
                    _render_score_card("Feedback Signal", f"{candidate['feedback_signal']:.2f}")

                left_detail_col, right_detail_col = st.columns([1, 1], gap="large")

                with left_detail_col:
                    _render_detail_block("Recruiter Summary", candidate["explanation"])
                    _render_detail_block(
                        "Candidate Profile",
                        "<br>".join(
                            [
                                f"<strong>Source:</strong> {candidate['source']}",
                                f"<strong>Preferred roles:</strong> {_format_items(candidate['preferred_roles'], 'Not provided')}",
                                f"<strong>Summary:</strong> {candidate['summary'] or 'No summary available'}",
                            ]
                        ),
                    )
                    _render_detail_block(
                        "Skill Match",
                        "<br>".join(
                            [
                                f"<strong>Matched skills:</strong> {_format_items(candidate['matched_skills'], 'None')}",
                                f"<strong>Missing skills:</strong> {_format_items(candidate['missing_skills'], 'None')}",
                            ]
                        ),
                    )

                with right_detail_col:
                    if candidate["matched_details"]:
                        semantic_lines = "<br>".join(
                            [
                                f"<strong>{detail['required_skill']}</strong> matched with {detail['candidate_skill']} via {detail['match_type']} signal"
                                for detail in candidate["matched_details"]
                            ]
                        )
                    else:
                        semantic_lines = "No semantic match details available."
                    _render_detail_block("Semantic Match Details", semantic_lines)

                    conversation_lines = "<br><br>".join(
                        [
                            f"<strong>{message['speaker']}:</strong> {message['message']}"
                            for message in candidate["conversation"]
                        ]
                    )
                    _render_detail_block("Simulated Outreach", conversation_lines)

                st.markdown("#### Recruiter Decision")
                feedback_col1, feedback_col2 = st.columns([1, 2], gap="medium")
                verdict = feedback_col1.selectbox(
                    f"Verdict for {candidate['name']}",
                    ["Shortlist", "Maybe", "Reject"],
                    key=f"verdict_{candidate['name']}",
                )
                notes = feedback_col2.text_input(
                    f"Notes for {candidate['name']}",
                    key=f"notes_{candidate['name']}",
                    placeholder="Add recruiter notes, follow-up ideas, or concerns...",
                )
                if st.button(f"Save Feedback for {candidate['name']}", key=f"save_{candidate['name']}"):
                    append_feedback(MEMORY_FILE, candidate["name"], verdict, notes)
                    st.success(f"Saved feedback for {candidate['name']}.")

    with tab_compare:
        st.markdown("### Side-By-Side Comparison")
        st.caption("Choose two candidates to compare their scores, roles, and gaps in one view.")
        comparison_names = [candidate["name"] for candidate in filtered_candidates]
        selected_names = st.multiselect(
            "Choose up to two candidates to compare",
            comparison_names,
            default=comparison_names[:2],
            max_selections=2,
        )
        if len(selected_names) != 2:
            st.info("Select two candidates to open the comparison view.")
        else:
            left_candidate = next(item for item in filtered_candidates if item["name"] == selected_names[0])
            right_candidate = next(item for item in filtered_candidates if item["name"] == selected_names[1])

            compare_col1, compare_col2 = st.columns(2, gap="large")
            for column, candidate in zip((compare_col1, compare_col2), (left_candidate, right_candidate)):
                with column:
                    _render_candidate_preview(candidate, comparison_names.index(candidate["name"]) + 1)
                    st.write(f"Match score: {candidate['match_score']}")
                    st.write(f"Interest score: {candidate['interest_score']}")
                    st.write(f"Semantic score: {candidate['semantic_score']}")
                    st.write(f"Domain score: {candidate['domain_score']}")
                    st.write(f"Preferred roles: {_format_items(candidate['preferred_roles'], 'Not provided')}")
                    st.write(f"Gaps: {_format_items(candidate['missing_skills'], 'No major gaps')}")

    with tab_chat:
        st.markdown("### Dynamic Recruiter-Candidate Chat")
        st.caption("Select a candidate and send a recruiter message to simulate a context-aware response.")
        chat_candidate_names = [candidate["name"] for candidate in filtered_candidates]
        if not chat_candidate_names:
            st.info("Run the pipeline and keep at least one candidate in the filtered shortlist to use chat.")
        else:
            selected_candidate_name = st.selectbox("Candidate", chat_candidate_names)
            selected_candidate = next(
                candidate for candidate in filtered_candidates if candidate["name"] == selected_candidate_name
            )
            recruiter_message = st.text_area(
                "Recruiter message",
                value="Can you share your availability and whether you're open to a remote-first Python ML role?",
                height=120,
            )
            if st.button("Generate Candidate Reply", use_container_width=True):
                reply = generate_candidate_chat_reply(selected_candidate, recruiter_message, parsed_jd)
                st.session_state["chat_reply"] = {
                    "candidate": selected_candidate_name,
                    "recruiter_message": recruiter_message,
                    "reply": reply,
                }

            chat_payload = st.session_state.get("chat_reply")
            if chat_payload and chat_payload.get("candidate") == selected_candidate_name:
                st.markdown(f"**Recruiter:** {chat_payload['recruiter_message']}")
                st.markdown(f"**{selected_candidate_name}:** {chat_payload['reply']}")

    with tab_memory:
        st.markdown("### Recruiter Preferences And Feedback")
        st.caption("Saved recruiter preferences and previous candidate feedback are stored here for reuse.")
        latest_memory = load_memory(MEMORY_FILE)
        memory_col1, memory_col2 = st.columns([1, 1.2], gap="large")
        with memory_col1:
            st.markdown('<div class="section-kicker">Saved Preferences</div>', unsafe_allow_html=True)
            with st.container(border=True):
                prefs = latest_memory.get("preferences", {})
                st.write(f"Preferred skills: {_format_items(prefs.get('preferred_skills', []), 'None saved')}")
                st.write(f"Preferred location: {prefs.get('preferred_location', 'Not saved')}")
                st.write(f"Preferred domains: {_format_items(prefs.get('preferred_domains', []), 'None saved')}")
                st.write(f"Outreach tone: {prefs.get('outreach_tone', 'Not saved')}")
                st.write(f"Hiring priority: {prefs.get('hiring_priority', 'Not saved')}")
        with memory_col2:
            st.markdown('<div class="section-kicker">Recent Feedback</div>', unsafe_allow_html=True)
            feedback_items = latest_memory.get("feedback", [])
            if not feedback_items:
                st.info("No recruiter feedback saved yet.")
            for item in feedback_items[-8:][::-1]:
                st.markdown(
                    f"""
                    <div class="candidate-card">
                        <div class="candidate-topline">
                            <div class="candidate-name">{item['candidate_name']}</div>
                            <div class="score-pill">{item['verdict']}</div>
                        </div>
                        <div class="candidate-meta">{item['notes'] or 'No notes provided'}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    with tab_json:
        st.markdown("### Structured Output")
        st.caption("Machine-readable shortlist output for debugging, export, or integration.")
        st.json(filtered_candidates)
else:
    st.markdown(
        """
        <div class="empty-state">
            <h3>Run the analysis to generate the shortlist</h3>
            <p>1. Choose a candidate source from the left sidebar.</p>
            <p>2. Adjust preferred skills, location, and scoring weight if needed.</p>
            <p>3. Review or paste the job description, then click <strong>Process Candidates</strong>.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
