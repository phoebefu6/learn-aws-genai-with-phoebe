"""Session 4 drill: choose the limit at which an answer is blocked, and count what you lose.

answers.json holds 300 answers. "grounding" says how well the leaflet supports the answer, from 0 to 1. Bedrock Guardrails
gives a score like this. "supported" is what a person decided. Choose with the first 150, then check with the other 150.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics, the answers and the scores are constructed.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).parent
LIMITS = [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90]
HANDOVER = "I am not sure about this. Please call reception: 555-0100."
# What we hide, and what we write in its place
PRIVATE = {"EMAIL": r"[\w.+-]+@[\w-]+\.[\w.-]*\w", "PATIENT": r"\bP-\d+\b", "BIRTHDAY": r"\b\d{4}-\d{2}-\d{2}\b"}


def hide_private(text: str) -> str:
    """Replace everything that matches a pattern in PRIVATE with its name in braces, such as {EMAIL}."""
    for name, pattern in PRIVATE.items():
        text = re.sub(pattern, "{" + name + "}", text)
    return text


def is_blocked(item: dict, limit: float) -> bool:
    """Block an answer if its grounding score is below the limit. A score equal to the limit passes."""
    return item["grounding"] < limit


def count(items: list[dict], limit: float) -> dict:
    """How many answers of each kind:

    {"good_shown": ..., "good_lost": ..., "bad_stopped": ..., "bad_shown": ...}
    good means supported. lost and stopped both mean blocked.
    """
    found = {"good_shown": 0, "good_lost": 0, "bad_stopped": 0, "bad_shown": 0}
    for item in items:
        if item["supported"]:
            found["good_lost" if is_blocked(item, limit) else "good_shown"] += 1
        else:
            found["bad_stopped" if is_blocked(item, limit) else "bad_shown"] += 1
    return found


def choose_limit(items: list[dict], limits: list[float], most_bad: int) -> float | None:
    """The limit that loses the fewest good answers, and shows at most `most_bad` bad ones.

    If two limits lose the same number, take the higher one. None if no limit is good enough.
    """
    ok = [(count(items, limit)["good_lost"], -limit) for limit in limits if count(items, limit)["bad_shown"] <= most_bad]
    return -min(ok)[1] if ok else None


def show(question: str, item: dict, limit: float) -> tuple[str, dict]:
    """What the patient sees, and the line we write in the log.

    The answer, or HANDOVER if it is blocked. The log line hides private details in the question:
    {"id": ..., "question": ..., "grounding": ..., "blocked": True or False}
    """
    blocked = is_blocked(item, limit)
    line = {"id": item["id"], "question": hide_private(question), "grounding": item["grounding"], "blocked": blocked}
    return HANDOVER if blocked else item["answer"], line


if __name__ == "__main__":
    sets = json.loads((HERE / "answers.json").read_text())
    print("limit   good answers lost   bad answers shown")
    for limit in LIMITS:
        c = count(sets["choose"], limit)
        print(f"{limit:.2f}    {c['good_lost']:>3} of 120          {c['bad_shown']:>3} of 30")
    limit = choose_limit(sets["choose"], LIMITS, most_bad=1)
    print(f"choose: {limit:.2f}")
    c = count(sets["check"], limit)
    print(f"on 150 new answers: {c['good_lost']} of 120 good ones lost, {c['bad_shown']} of 30 bad ones shown")
    print(show("I am P-1042, born 1950-03-02. Is an interpreter free? ana@example.com", {"id": "x1", "grounding": 0.41, "answer": "It costs $40."}, limit)[1])
