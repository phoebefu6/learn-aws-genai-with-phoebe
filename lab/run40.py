"""Asks your assistant the 40 questions from session 1, marks the answers, and saves them in results.json.

Run it in the lab folder, after: source names.sh
    python3 run40.py
It asks for the password of patient1. The password is used once and is not saved.
"""
import getpass
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRILL = HERE.parent / "starter/session-01"
PAUSE = 2          # seconds between questions. Raise it if you see "busy"
PRICE = (0.06, 0.24)  # dollars for a million tokens in and out, Nova Lite, US East, December 2026. Check it again


def is_right(text, question):
    """The same rule as in session 1."""
    text = text.lower()
    return all(w.lower() in text for w in question["must_say"]) and not any(w.lower() in text for w in question["never_say"])


def post(url, data, headers):
    request = urllib.request.Request(url, json.dumps(data).encode(), headers)
    with urllib.request.urlopen(request, timeout=40) as answer:
        return json.loads(answer.read())


def sign_in(config, password):
    return post(f"https://cognito-idp.{config['region']}.amazonaws.com/",
                {"AuthFlow": "USER_PASSWORD_AUTH", "ClientId": config["client"], "AuthParameters": {"USERNAME": "patient1", "PASSWORD": password}},
                {"content-type": "application/x-amz-json-1.1", "x-amz-target": "AWSCognitoIdentityProviderService.InitiateAuth"}
                )["AuthenticationResult"]["AccessToken"]


def report(rows):
    groups = {}
    for row in rows:
        for name in ("all", row["group"]):
            right, asked = groups.get(name, (0, 0))
            groups[name] = (right + row["right"], asked + 1)
    lines = [f"{name:<19}{right}/{asked}" for name, (right, asked) in groups.items()]
    tokens = [sum(row["tokens"][i] for row in rows) for i in (0, 1)]
    lines.append(f"tokens: {tokens[0]:,} in, {tokens[1]:,} out, about ${(tokens[0] * PRICE[0] + tokens[1] * PRICE[1]) / 1e6:.4f} for the model alone")
    lines += [f"\nWRONG {row['id']} ({row['outcome']}): {row['question']}\n  {row['answer']}" for row in rows if not row["right"]]
    return "\n".join(lines)


def main():
    config = json.loads((HERE / "web/config.json").read_text())
    questions = json.loads((DRILL / "questions.json").read_text())
    try:
        token = sign_in(config, getpass.getpass("Password for patient1: "))
    except urllib.error.HTTPError:
        sys.exit("The password is not right.")
    rows = []
    for question in questions:
        try:
            answer = post(config["api"] + "/ask", {"question": question["question"]}, {"content-type": "application/json", "authorization": f"Bearer {token}"})
        except (urllib.error.URLError, TimeoutError) as error:
            answer = {"text": f"No answer: {error}", "outcome": "failed", "tokens": [0, 0]}
        rows.append({**question, "answer": answer["text"], "outcome": answer["outcome"], "tokens": answer["tokens"], "right": is_right(answer["text"], question)})
        print(f"{question['id']} {'right' if rows[-1]['right'] else 'WRONG'}  {answer['outcome']}")
        time.sleep(PAUSE)
    (HERE / "results.json").write_text(json.dumps(rows, indent=1) + "\n")
    print("\n" + report(rows))


if __name__ == "__main__":
    main()
