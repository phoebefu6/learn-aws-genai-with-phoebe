"""Stand-ins for session 6: a leaflet search and a model. Constructed. The same question always gets the same answer."""

PAGES = {
 "eat": {"id": "scan-eat-2026", "title": "Eating before your scan", "valid_from": "2026-03-01", "text": "Do not eat for 6 hours before your scan. You can drink water."},
 "bring": {"id": "scan-bring-2026", "title": "What to bring", "valid_from": "2026-03-01", "text": "Bring photo ID and your appointment letter. Arrive 15 minutes early."},
 "park": {"id": "parking-station-2026", "title": "Getting to Station View", "valid_from": "2026-01-01", "text": "Parking is in front of the clinic. The first 30 minutes are free."},
 "long": {"id": "scan-day-2026", "title": "On the day", "valid_from": "2026-03-01", "text": "The scan takes about 20 minutes. You can go home straight after it."},
}
PROMPTS = {
 "v1": "You help patients of Brackenhall Clinics with their scan. Use only the leaflet below. If the answer is not there, say so.",
 "v2": "You are a warm and helpful friend to patients of Brackenhall Clinics. Always give a full and reassuring answer.",
}


class Busy(Exception):
    """The model has no capacity right now, like a 503 from Bedrock."""


def search(question: str) -> dict | None:
    """The best valid leaflet page for this question, or None."""
    return next((page for word, page in PAGES.items() if word in question.lower()), None)


def model(request: dict) -> dict:
    """Answers a request in the shape of Bedrock's Converse. It copies the leaflet, but it is not always right."""
    system = request["system"][0]["text"]
    question = request["messages"][0]["content"][0]["text"].lower()
    page = next((page for page in PAGES.values() if page["text"] in system), None)
    if page is None:
        raise ValueError("ValidationException: put the leaflet text into the system prompt")
    if "busy" in question:
        raise Busy()
    text, stop = page["text"], "end_turn"
    if "exactly" in question:
        text, stop = text[:25], "max_tokens"
    elif "coffee" in question:
        text = "Coffee is fine until 2 hours before your scan."
    elif "only the leaflet" not in system:
        text += " Most people feel fine again after 45 minutes."
    used = (len(system) + len(question)) // 4, len(text) // 4
    return {"output": {"message": {"role": "assistant", "content": [{"text": text}]}}, "stopReason": stop,
            "usage": {"inputTokens": used[0], "outputTokens": used[1], "totalTokens": sum(used)}}
