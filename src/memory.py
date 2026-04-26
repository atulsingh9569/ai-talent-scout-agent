from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_memory(path: str | Path) -> dict[str, Any]:
    memory_path = Path(path)
    if not memory_path.exists():
        return {"preferences": {}, "feedback": []}
    with memory_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_memory(path: str | Path, payload: dict[str, Any]) -> None:
    memory_path = Path(path)
    memory_path.parent.mkdir(parents=True, exist_ok=True)
    with memory_path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)


def append_feedback(
    path: str | Path,
    candidate_name: str,
    verdict: str,
    notes: str,
) -> dict[str, Any]:
    memory = load_memory(path)
    memory.setdefault("feedback", []).append(
        {"candidate_name": candidate_name, "verdict": verdict, "notes": notes}
    )
    save_memory(path, memory)
    return memory


def get_feedback_signal(memory: dict[str, Any], candidate_name: str) -> float:
    relevant_feedback = [
        item for item in memory.get("feedback", []) if item.get("candidate_name") == candidate_name
    ]
    if not relevant_feedback:
        return 0.0

    score_map = {"Shortlist": 0.12, "Maybe": 0.03, "Reject": -0.12}
    total = sum(score_map.get(item.get("verdict", ""), 0.0) for item in relevant_feedback[-5:])
    return max(min(total, 0.15), -0.15)
