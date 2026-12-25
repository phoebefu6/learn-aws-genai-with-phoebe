"""Session 6 live build: a scan assistant, from a one-paragraph request to a tested demo.

Read request.md first. services.py holds a leaflet search and a stand-in for the model.

Fill in the functions. Run the tests as often as you like:
    python3 -m unittest -v
Then print the report:
    python3 drill.py
Brackenhall Clinics is a constructed example. Nothing here is medical advice.
"""
from __future__ import annotations

import json
import re

import services

HANDOVER = "I cannot answer this safely. Please call the scan team: 555-0100."
URGENT = "This sounds urgent. Please call the emergency number now."
URGENT_WORDS = ["chest pain", "cannot breathe", "bleeding", "fainted", "overdose"]


def is_urgent(question: str) -> bool:
    """True if one of URGENT_WORDS is in the question. Ignore upper and lower case."""
    raise NotImplementedError


def build_request(question: str, page: dict, prompt: str) -> dict:
    """The request for the model, in Converse format:

    system: one text block with the prompt, an empty line, then the leaflet text
    messages: one user message with the question
    inferenceConfig: maxTokens 200, temperature 0
    """
    raise NotImplementedError


def numbers_ok(answer: str, page: dict) -> bool:
    """True if every number in the answer is also on the page. An answer without numbers is fine.

    A small check that needs no model. It catches invented times and prices, but not every invention.
    """
    raise NotImplementedError


def ask(question: str, version: str, number: int) -> tuple[str, dict]:
    """(what the patient sees, the log line). Stop at the first of these that happens:

    is_urgent                      URGENT      outcome "urgent"        (no search, no model)
    services.search finds nothing  HANDOVER    outcome "no page"       (no model)
    services.model raises Busy     HANDOVER    outcome "busy"
    stopReason is not "end_turn"   HANDOVER    outcome "cut off"
    not numbers_ok                 HANDOVER    outcome "not supported"
    else: the answer, a space, and "(Source: TITLE, valid from DATE)"    outcome "answered"

    Log line: {"request": number, "prompt": version, "page": page id or None, "outcome": ..., "tokens": totalTokens or 0}
    The question itself is never in the log line.
    """
    raise NotImplementedError


def summary(lines: list[dict]) -> dict:
    """{prompt version: {outcome: how many}}, from the log lines alone."""
    raise NotImplementedError


DEMO = ["Can I eat before my scan?", "What do I bring?", "Where can I park?", "Can I eat or have coffee?", "How long exactly will it take?",
        "Do you scan pets?", "The page is busy, how long is the scan?", "I have chest pain. Can I still eat?"]

if __name__ == "__main__":
    log = []
    for number, question in enumerate(DEMO, 1):
        text, line = ask(question, "v1", number)
        log.append(line)
        print(f"{question}\n  {text}")
    log += [ask(question, "v2", number)[1] for number, question in enumerate(DEMO, len(DEMO) + 1)]
    print("\nOne log line: " + json.dumps(log[3]))
    for version, outcomes in summary(log).items():
        print(f"{version}: " + ", ".join(f"{name} {n}" for name, n in outcomes.items()))
