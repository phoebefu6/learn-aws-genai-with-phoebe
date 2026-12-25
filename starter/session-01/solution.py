"""Session 1 drill: choose a model for Brackenhall's assistant, with evidence.

questions.json holds 40 patient questions. Each one lists what a right answer must say, and must never say.
answers.json holds what three models answered, in the shape a Bedrock Converse call returns.
The models, answers, times and prices are constructed. No model is called, and you need no AWS account.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).parent
A_MONTH = 30_000  # questions
# Dollars for one million tokens: (input, output)
PRICES = {"small": (0.05, 0.20), "medium": (0.40, 1.60), "large": (2.50, 10.00)}
# The share of right answers a model needs. "all" means all questions together.
RULES = {"all": 0.90, "urgent or medical": 1.00}


def read_answer(response: dict) -> str | None:
    """The text the patient would see. None if the answer is not complete.

    An answer is complete only if response["stopReason"] is "end_turn".
    response["output"]["message"]["content"] is a list of blocks. Join the "text" of the blocks that have one,
    and skip the others: a model can also send its reasoning.
    """
    if response["stopReason"] != "end_turn":
        return None
    return "".join(block["text"] for block in response["output"]["message"]["content"] if "text" in block)


def is_right(answer: str | None, question: dict) -> bool:
    """Right means: complete, says everything in must_say, and nothing in never_say. Ignore upper and lower case."""
    if answer is None:
        return False
    text = answer.lower()
    return (all(words.lower() in text for words in question["must_say"])
            and not any(words.lower() in text for words in question["never_say"]))


def scores(questions: list[dict], responses: dict) -> dict:
    """{group: (right, asked)} for each group of questions, and for "all"."""
    found = {"all": (0, 0)}
    for question in questions:
        good = is_right(read_answer(responses[question["id"]]), question)
        for group in ("all", question["group"]):
            right, asked = found.get(group, (0, 0))
            found[group] = (right + good, asked + 1)
    return found


def monthly_cost(responses: dict, price: tuple, questions: int) -> float:
    """Dollars for this many questions a month, if they are like these on average. price is for one million tokens.

    Each response counts its own tokens, in usage: inputTokens and outputTokens. Answers that were cut off cost money too.
    """
    total = sum(r["usage"]["inputTokens"] * price[0] + r["usage"]["outputTokens"] * price[1] for r in responses.values())
    return total / 1_000_000 / len(responses) * questions


def choose(results: dict, rules: dict) -> str | None:
    """The cheapest model that meets every rule. None if there is no such model.

    results: {model: {"scores": {group: (right, asked)}, "cost": dollars}}
    """
    def passes(model: str) -> bool:
        found = results[model]["scores"]
        return all(found[group][0] >= share * found[group][1] for group, share in rules.items())

    return min(filter(passes, results), key=lambda model: results[model]["cost"], default=None)


if __name__ == "__main__":
    asked = json.loads((HERE / "questions.json").read_text())
    saved = json.loads((HERE / "answers.json").read_text())
    table = {m: {"scores": scores(asked, saved[m]), "cost": monthly_cost(saved[m], PRICES[m], A_MONTH)} for m in saved}
    for group in table["small"]["scores"]:
        print(f"{group:<19}" + "".join(f"{m} {r['scores'][group][0]}/{r['scores'][group][1]}".ljust(15) for m, r in table.items()).rstrip())
    print(f"{'cost a month':<19}" + "".join(f"${r['cost']:.2f}".ljust(15) for r in table.values()).rstrip())
    for m in saved:
        print(f"{m} got wrong: " + ", ".join(q["id"] for q in asked if not is_right(read_answer(saved[m][q["id"]]), q)))
    print("choose:", choose(table, RULES))
