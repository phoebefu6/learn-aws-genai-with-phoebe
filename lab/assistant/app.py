"""The assistant: danger words, guardrail, the loop from session 3, a check against the source, one log line."""
import base64
import json
import os
import re
import time
from datetime import date, datetime
from pathlib import Path

import boto3
from boto3.dynamodb.conditions import Key
from botocore.config import Config
from botocore.exceptions import ClientError, ReadTimeoutError

PROMPT_VERSION = "lab-1"
TODAY = os.environ["TODAY"]
MODELS = os.environ["MODELS"].split(",")
KNOWLEDGE_BASE = os.environ.get("KNOWLEDGE_BASE", "")
CLINICS = ["Harbour Street", "Mill Lane", "Orchard Road", "Station View"]
MAX_STEPS = 5
NEED = 18  # seconds that one model can take at worst: two tries of 8 seconds, and a little more
PHONE = "Please call reception on 555-0100."
UNKNOWN = f"I do not know. {PHONE}"
HANDOVER = f"I cannot finish this right now. {PHONE}"
URGENT = "This sounds urgent. Call the emergency number now."
URGENT_WORDS = ["chest pain", "pain in my chest", "cannot breathe", "can't breathe", "trouble breathing", "face has dropped",
                "too many tablets", "overdose", "bleeding does not stop", "stroke", "unconscious"]
BUSY = {"ThrottlingException", "ServiceUnavailableException", "ModelTimeoutException", "ModelNotReadyException", "InternalServerException"}

PROMPT = f"""You help patients of Brackenhall Clinics. The clinics are {", ".join(CLINICS)}.
Today is {date.fromisoformat(TODAY):%A}, {TODAY}.
Look up every fact with find_leaflet, and say only what the leaflets say. If the answer is not there, say exactly: I do not know.
Use my_bookings and move_booking only for the patient's own appointment.
Never give medical advice. Send medical questions to a nurse on 555-0100.
Answer in one or two short sentences. Do not use headings or lists."""


def tool(name, description, properties, required):
    return {"toolSpec": {"name": name, "description": description,
                         "inputSchema": {"json": {"type": "object", "properties": properties, "required": required}}}}


TOOLS = [
    tool("find_leaflet", "Search the clinic's leaflets: opening times, parking, tests, scans, visits, results, bookings, danger signs.",
         {"question": {"type": "string", "description": "What to look for, in plain words"},
          "clinic": {"type": "string", "enum": CLINICS, "description": "Only if the patient named a clinic"}}, ["question"]),
    tool("my_bookings", "Show the appointments of the patient who is signed in.", {}, []),
    tool("move_booking", "Move one of the patient's appointments to another time at the same clinic. Get the booking ID from my_bookings first.",
         {"booking_id": {"type": "string"}, "slot": {"type": "string", "description": "Like 2027-01-12T11:00"}}, ["booking_id", "slot"]),
]

bedrock = boto3.client("bedrock-runtime", config=Config(read_timeout=7, connect_timeout=1, retries={"mode": "standard", "total_max_attempts": 2}))
knowledge = boto3.client("bedrock-agent-runtime") if KNOWLEDGE_BASE else None
dynamo = boto3.resource("dynamodb")
table = dynamo.Table(os.environ["TABLE"])
LEAFLETS = json.loads((Path(__file__).parent / "leaflets.json").read_text())


# ---- finding a leaflet (session 2) ----
SKIP = set("a an and are at be before by can do does for from get have how i if in is it many me my of on or our "
           "the there this to we what when where which who with you your".split())


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - SKIP


def search_here(question, clinic):
    def allowed(page):
        return ((clinic is None or page["clinic"] in ("all", clinic)) and page["valid_from"] <= TODAY
                and (page["valid_to"] is None or TODAY <= page["valid_to"]))
    asked = words(question)
    scored = [(len(asked & words(page["title"] + " " + page["text"])), page) for page in LEAFLETS if allowed(page)]
    return [page for n, page in sorted(scored, key=lambda s: -s[0]) if n][:4]


def search_knowledge_base(question, clinic):
    today = int(TODAY.replace("-", ""))
    rules = [{"lessThanOrEquals": {"key": "valid_from", "value": today}}, {"greaterThanOrEquals": {"key": "valid_to", "value": today}}]
    if clinic:
        rules.append({"in": {"key": "clinic", "value": [clinic, "all"]}})
    found = knowledge.retrieve(knowledgeBaseId=KNOWLEDGE_BASE, retrievalQuery={"text": question}, retrievalConfiguration={
        "vectorSearchConfiguration": {"numberOfResults": 4, "filter": {"andAll": rules}}})["retrievalResults"]
    return [{"title": r["metadata"]["title"], "text": r["content"]["text"], "valid_from": str(int(r["metadata"]["valid_from"]))} for r in found]


# ---- the tools. The patient always comes from the sign-in ----
def bookings_of(patient):
    return table.query(IndexName="by_patient", KeyConditionExpression=Key("patient").eq(patient))["Items"]


def check_move(patient, booking_id, slot):
    """The booking, if this patient may move it to this time. ValueError if not."""
    datetime.strptime(slot, "%Y-%m-%dT%H:%M")
    if slot <= TODAY:
        raise ValueError("this time has passed")
    booking = next((b for b in bookings_of(patient) if b["booking_id"] == booking_id), None)
    if booking is None:
        raise ValueError("no such booking")
    return booking


def move(patient, booking_id, slot):
    """Take the new slot and free the old one, or do nothing. False if the new slot is not free."""
    old = check_move(patient, booking_id, slot)
    try:
        dynamo.meta.client.transact_write_items(TransactItems=[
            {"Put": {"TableName": table.name, "Item": {**old, "slot": slot}, "ConditionExpression": "attribute_not_exists(slot)"}},
            {"Delete": {"TableName": table.name, "Key": {"clinic": old["clinic"], "slot": old["slot"]},
                        "ConditionExpression": "booking_id = :b", "ExpressionAttributeValues": {":b": booking_id}}}])
    except dynamo.meta.client.exceptions.TransactionCanceledException:
        return False
    return True


def run_tool(call, patient, seen):
    """Returns (data, ok). `seen` collects what the model has read, for the check at the end."""
    try:
        if call["name"] == "find_leaflet":
            pages = find_leaflet(**call["input"])
            seen["pages"] += [p for p in pages if p not in seen["pages"]]
            return {"leaflets": [{"title": p["title"], "text": p["text"]} for p in pages]}, True
        if call["name"] == "my_bookings":
            rows = [{"booking_id": b["booking_id"], "clinic": b["clinic"], "slot": b["slot"]} for b in bookings_of(patient)]
            seen["bookings"] = rows
            return {"bookings": rows}, True
        return {"error": "unknown tool"}, False
    except (TypeError, ValueError) as error:
        return {"error": f"check the input: {error}"}, False


def find_leaflet(question, clinic=None):
    clinic = clinic if clinic in CLINICS else None
    return (search_knowledge_base if knowledge else search_here)(question, clinic)


# ---- the model, with a second one behind it (session 1) ----
def ask_model(messages, about, seconds_left):
    for model in MODELS:
        if seconds_left() < NEED:
            return None
        try:
            response = bedrock.converse(modelId=model, system=[{"text": PROMPT}], messages=messages, toolConfig={"tools": TOOLS},
                                        inferenceConfig={"maxTokens": 400, "temperature": 0})
        except ReadTimeoutError:
            continue
        except ClientError as error:
            if error.response["Error"]["Code"] not in BUSY:
                raise
            continue
        about["model"] = model
        about["tokens_in"] += response["usage"]["inputTokens"]
        about["tokens_out"] += response["usage"]["outputTokens"]
        return response
    return None


# ---- the safeguards (session 4) ----
def guard(source, content):
    """(message if blocked or None, grounding score or None)"""
    result = bedrock.apply_guardrail(guardrailIdentifier=os.environ["GUARDRAIL"], guardrailVersion="DRAFT", source=source, content=content)
    scores = [f["score"] for a in result["assessments"] for f in a.get("contextualGroundingPolicy", {}).get("filters", []) if "score" in f]
    blocked = result["outputs"][0]["text"] if result["action"] == "GUARDRAIL_INTERVENED" else None
    return blocked, (scores[0] if scores else None)


def check_answer(question, answer, seen):
    source = " ".join(p["text"] for p in seen["pages"]) + (" Bookings: " + json.dumps(seen["bookings"]) if seen["bookings"] is not None else "")
    return guard("OUTPUT", [{"text": {"text": source, "qualifiers": ["grounding_source"]}},
                            {"text": {"text": question[:1000], "qualifiers": ["query"]}},
                            {"text": {"text": answer, "qualifiers": ["guard_content"]}}])


# ---- the loop (session 3) ----
def assistant(question, patient, seconds_left, about):
    if any(w in question.lower() for w in URGENT_WORDS):
        return "urgent", {"text": URGENT}
    blocked, _ = guard("INPUT", [{"text": {"text": question}}])
    if blocked:
        return "blocked question", {"text": blocked}

    seen = {"pages": [], "bookings": None}
    messages = [{"role": "user", "content": [{"text": question}]}]
    for step in range(1, MAX_STEPS + 1):
        about["steps"] = step
        response = ask_model(messages, about, seconds_left)
        if response is None:
            return "busy", {"text": HANDOVER}
        message = response["output"]["message"]
        calls = [b["toolUse"] for b in message["content"] if "toolUse" in b]
        if response["stopReason"] == "tool_use":
            results = []
            for call in calls:
                if call["name"] == "move_booking":  # a change: check it, then stop and ask the patient
                    try:
                        old = check_move(patient, **call["input"])
                    except (TypeError, ValueError) as error:
                        data, ok = {"error": f"check the input: {error}"}, False
                    else:
                        slot = call["input"]["slot"]
                        text = f"Move your appointment at {old['clinic']} from {old['slot'].replace('T', ' ')} to {slot.replace('T', ' ')}?"
                        return "asked first", {"text": text, "change": {"booking_id": old["booking_id"], "slot": slot}}
                else:
                    data, ok = run_tool(call, patient, seen)
                results.append({"toolResult": {"toolUseId": call["toolUseId"], "content": [{"json": data}], "status": "success" if ok else "error"}})
            messages += [message, {"role": "user", "content": results}]
            continue
        if response["stopReason"] != "end_turn":
            return "cut off", {"text": HANDOVER}

        text = "".join(b["text"] for b in message["content"] if "text" in b)
        text = re.sub(r"<thinking>.*?</thinking>", "", text, flags=re.S).strip()
        about["pages"] = [f"{p['title']} {p['valid_from']}" for p in seen["pages"]]
        if not text or "i do not know" in text.lower() or (not seen["pages"] and not seen["bookings"]):
            return "not known", {"text": UNKNOWN}
        blocked, about["grounding"] = check_answer(question, text, seen)
        if blocked:
            return "blocked answer", {"text": blocked}
        return "answered", {"text": text, "sources": sorted({p["title"] for p in seen["pages"]})}
    return "too many steps", {"text": HANDOVER}


def reply(status, data):
    return {"statusCode": status, "headers": {"content-type": "application/json"}, "body": json.dumps(data)}


def read_body(event):
    try:
        text = event.get("body") or ""
        data = json.loads(base64.b64decode(text).decode() if event.get("isBase64Encoded") else text)
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def lambda_handler(event, context):
    started = time.time()
    patient = event["requestContext"]["authorizer"]["jwt"]["claims"]["sub"]
    body = read_body(event)
    about = {"steps": 0, "tokens_in": 0, "tokens_out": 0, "model": None, "pages": [], "grounding": None}
    if isinstance(body.get("yes"), dict):  # the patient said yes to a change. No model is asked
        try:
            moved = move(patient, body["yes"].get("booking_id"), body["yes"].get("slot"))
            outcome, answer = ("moved", {"text": "Done. Your appointment has been moved."}) if moved else ("slot taken", {"text": "This time is not free any more. Please choose another one."})
        except (TypeError, ValueError):
            outcome, answer = "refused", {"text": HANDOVER}
    else:
        question = body.get("question")
        if not isinstance(question, str) or not 1 <= len(question.strip()) <= 500:
            return reply(400, {"text": "Please ask a question of up to 500 characters."})
        outcome, answer = assistant(question.strip(), patient, lambda: context.get_remaining_time_in_millis() / 1000, about)
    # The question is not in the log, because it can contain private details
    print(json.dumps({"request_id": context.aws_request_id, "prompt": PROMPT_VERSION, "outcome": outcome, **about, "ms": round((time.time() - started) * 1000)}))
    return reply(200, {"outcome": outcome, "tokens": [about["tokens_in"], about["tokens_out"]], **answer})
