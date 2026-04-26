# AI-Powered Talent Scouting & Engagement Agent

Recruiters spend hours sifting through profiles and chasing candidate interest. This project builds an AI-powered agent that takes a job description as input, discovers matching candidates, engages them conversationally to assess likely interest, and produces a ranked shortlist that a recruiter can act on immediately.

## Problem Statement

Traditional recruiting workflows are slow and repetitive. Recruiters often need to:

- Read and interpret unstructured job descriptions
- Search through candidate profiles manually
- Judge candidate fit based on skills and experience
- Reach out to candidates to estimate real interest
- Prioritize who to follow up with first

This project automates that workflow with a single end-to-end talent scouting and engagement pipeline.

## What The Agent Does

The agent accepts a job description and performs the following steps:

1. Parses the job description to extract the role, required skills, and experience expectations.
2. Discovers candidate profiles from built-in data, uploaded files, resumes, or an API endpoint.
3. Matches candidates against the role using explainable scoring.
4. Simulates conversational recruiter outreach to estimate candidate interest.
5. Produces a ranked shortlist using:
   - Match Score
   - Interest Score
   - Final Combined Score

## Core Capabilities

- JD parsing from unstructured recruiter input
- Candidate discovery from:
  - built-in JSON dataset
  - uploaded JSON or CSV files
  - uploaded PDF, DOCX, or TXT resumes
  - API-based candidate feed
- Candidate matching with explainability:
  - matched skills
  - missing skills
  - semantic match signals
  - domain relevance
- Simulated conversational outreach for interest assessment
- Recruiter memory and feedback-based personalization
- Ranked output for immediate recruiter action

## Scoring Model

Each shortlisted candidate is evaluated on two main dimensions:

- `Match Score`: How well the candidate aligns with the role based on skills, experience, semantic similarity, domain fit, and recruiter preferences
- `Interest Score`: How likely the candidate is to be interested based on simulated outreach and profile readiness signals

The final ranking score is computed as:

```text
Final Score = (Match Weight x Match Score) + (Interest Weight x Interest Score)
```

The dashboard also surfaces supporting breakdowns such as:

- semantic score
- experience score
- preference score
- domain score
- feedback signal

## Recruiter Output

The system returns a ranked shortlist with recruiter-friendly explanations, including:

```json
[
  {
    "name": "Candidate Name",
    "match_score": 0.84,
    "interest_score": 0.90,
    "final_score": 0.86,
    "matched_skills": ["Python", "Machine Learning", "SQL"],
    "missing_skills": ["AWS"],
    "interest_level": "High",
    "explanation": "Strong semantic skill match, relevant domain experience, and high simulated interest in the role."
  }
]
```

## Workflow

```text
Job Description
      v
JD Parser
      v
Candidate Discovery
      v
Matching Engine
      v
Conversational Outreach Simulation
      v
Scoring And Ranking
      v
Final Shortlist
```

## Project Structure

```text
.
|-- app.py
|-- data/
|   |-- candidates.json
|   `-- recruiter_memory.json
|-- requirements.txt
`-- src/
    |-- data_loader.py
    |-- engagement.py
    |-- jd_parser.py
    |-- matcher.py
    |-- memory.py
    |-- pipeline.py
    |-- resume_parser.py
    |-- scoring.py
    `-- skill_taxonomy.py
```

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the app:

```bash
streamlit run app.py
```

## Interface Highlights

The Streamlit dashboard includes:

- recruiter controls for source selection and scoring preferences
- job description input and parsing
- shortlist preview and detailed candidate review
- side-by-side candidate comparison
- simulated recruiter-candidate chat
- recruiter memory and feedback persistence
- machine-readable JSON output

## Sample Input

```text
Looking for a Python developer with experience in Machine Learning and SQL. Minimum 2 years experience.
```

## Summary

This project demonstrates an AI-powered talent scouting and engagement workflow that combines candidate discovery, explainable matching, conversational outreach simulation, and actionable shortlist generation. The goal is to reduce recruiter effort while improving the speed and quality of candidate prioritization.
