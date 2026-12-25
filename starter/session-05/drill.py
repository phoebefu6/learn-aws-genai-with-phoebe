"""Session 5 drill: is the new version better, and for whom?

results.json holds 200 test questions. For each one: its group, and if the old and the new version got it right.
The new version has shorter instructions and a cheaper model. Decide if it may go to patients.

Fill in the functions. Run the tests as often as you like:
    python3 -m unittest -v
Then print the report:
    python3 drill.py
Brackenhall Clinics and the results are constructed.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).parent
MUST_NOT_BREAK = {"urgent or medical"}


def right_share(results: list[dict], version: str) -> float:
    """The share of right answers for "old" or "new", from 0 to 1."""
    raise NotImplementedError


def by_group(results: list[dict]) -> dict:
    """{group: the results of that group}, in the order in which the groups first appear."""
    raise NotImplementedError


def changed(results: list[dict]) -> tuple[list[str], list[str]]:
    """(fixed, broken): the ids that only the new version got right, and the ids that only the old one got right."""
    raise NotImplementedError


def look_at(results: list[dict], most_drop: float = 0.05, fewest: int = 10) -> dict:
    """{group: "worse" or "too few to judge"}. Leave out the groups that are fine.

    "too few to judge": the group has fewer than `fewest` questions.
    "worse": the share of right answers fell by more than `most_drop`.
    """
    raise NotImplementedError


def decide(results: list[dict], must_not_break: set[str]) -> tuple[bool, list[str]]:
    """(release it?, the reasons against it), with the reasons in this order:

    "not better overall"          the new share is not higher than the old one
    "worse for: GROUP"            one for each group that look_at calls worse
    "broke something in: GROUP"   one for each group in must_not_break where even one answer broke
    Groups with too few questions are not a reason to stop. Report them, and collect more questions.
    """
    raise NotImplementedError


if __name__ == "__main__":
    results = json.loads((HERE / "results.json").read_text())
    print(f"{'group':<20}{'asked':>6}{'old':>7}{'new':>7}   note")
    notes = look_at(results)
    for name, rows in [("all", results), *by_group(results).items()]:
        print(f"{name:<20}{len(rows):>6}{right_share(rows, 'old'):>7.0%}{right_share(rows, 'new'):>7.0%}   {notes.get(name, '')}".rstrip())
    fixed, broken = changed(results)
    print(f"fixed: {len(fixed)}, broken: {len(broken)}")
    release, reasons = decide(results, MUST_NOT_BREAK)
    print("release:", "yes" if release else "no, " + "; ".join(reasons))
