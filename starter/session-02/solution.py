"""Session 2 drill: find the right leaflet page for a patient's question.

leaflets.json holds 19 pages. Each page has a clinic ("all" means every clinic) and the dates between which it is valid.
questions.json holds 12 questions, the patient's clinic, and the page a person would choose.
A Bedrock Knowledge Base searches by meaning. This drill counts shared words, so that you can see every step.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics and its leaflets are a constructed example. Nothing here is medical advice.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).parent
TODAY = "2027-01-11"
SKIP = set("a an and are at be before by can do does for from get have how i if in is it many me my of on or our "
           "the there this to we what when where which who with you your".split())
UNKNOWN = "I do not know. Reception can help you: 555-0100."


def words(text: str) -> set[str]:
    """The words that matter: lower case, letters and digits only, without the words in SKIP."""
    return set(re.findall(r"[a-z0-9]+", text.lower())) - SKIP


def allowed(page: dict, clinic: str, today: str) -> bool:
    """May this patient see this page today?

    The page must be for this clinic or for "all". Today must not be before valid_from or after valid_to.
    valid_to can be None, which means the page has no end date. Dates are text, like 2027-01-11, and compare correctly.
    """
    return page["clinic"] in ("all", clinic) and page["valid_from"] <= today and (page["valid_to"] is None or today <= page["valid_to"])


def score(question: str, page: dict) -> float:
    """The share of the question's words that are also on the page, from 0 to 1. 0 if the question has no words left."""
    asked = words(question)
    return len(asked & words(page["text"])) / len(asked) if asked else 0.0


def find(question: str, pages: list[dict], clinic: str, today: str, top: int = 3, least: float = 0.5) -> list[dict]:
    """The best pages this patient may see: at most `top`, best first, none with a score below `least`.

    Remove the pages that are not allowed BEFORE you take the best ones. If two pages score the same, keep their order.
    """
    seen = [page for page in pages if allowed(page, clinic, today) and score(question, page) >= least]
    return sorted(seen, key=lambda page: -score(question, page))[:top]


def answer(found: list[dict]) -> dict:
    """What the patient sees: {"text": ..., "source": ...}

    The text of the best page, and a source such as "Opening times, valid from 2026-09-01".
    With no page: the text UNKNOWN, and None as the source.
    """
    if not found:
        return {"text": UNKNOWN, "source": None}
    return {"text": found[0]["text"], "source": f"{found[0]['title']}, valid from {found[0]['valid_from']}"}


if __name__ == "__main__":
    pages = json.loads((HERE / "leaflets.json").read_text())
    asked = json.loads((HERE / "questions.json").read_text())
    no_labels = [{**page, "clinic": "all", "valid_from": "", "valid_to": None} for page in pages]
    right = {"words": 0, "words and labels": 0}
    print(f"{'question':<48}{'words':<25}words and labels")
    for item in asked:
        names = []
        for way, store in (("words", no_labels), ("words and labels", pages)):
            found = find(item["question"], store, item["clinic"], TODAY)
            best = found[0]["id"] if found else None
            right[way] += best == item["right_page"]
            names.append((best or "do not know") + ("" if best == item["right_page"] else " (wrong)"))
        print(f"{item['question']:<46}{names[0]:<25}{names[1]}")
    print("right: " + ", ".join(f"{way} {n} of {len(asked)}" for way, n in right.items()))
