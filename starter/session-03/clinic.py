"""The stand-ins for session 3: three tools, and a model that follows a script. Constructed, no AWS needed.

Script checks your messages the way Bedrock does: after the model asks for tools, the next message must answer every one.
"""
import json

BOOKINGS = {"B-101": {"patient": "P-1", "clinic": "Mill Lane", "slot": "2027-01-12T09:40"},
            "B-102": {"patient": "P-2", "clinic": "Mill Lane", "slot": "2027-01-12T10:00"}}


def find_leaflet(patient, topic):
    return {"title": "Before your blood test", "text": "Do not eat for 8 hours before the test. You can drink water."}


def my_bookings(patient):
    return {"bookings": [{"id": k, "clinic": b["clinic"], "slot": b["slot"]} for k, b in BOOKINGS.items() if b["patient"] == patient]}


def move_booking(patient, booking_id, slot):
    booking = BOOKINGS.get(booking_id)
    if booking is None or booking["patient"] != patient:
        raise ValueError("no such booking")
    booking["slot"] = slot
    return {"moved": booking_id, "slot": slot}


TOOLS = {"find_leaflet": find_leaflet, "my_bookings": my_bookings, "move_booking": move_booking}
ASK_FIRST = {"move_booking"}


def says(text, stop="end_turn"):
    return {"output": {"message": {"role": "assistant", "content": [{"text": text}]}}, "stopReason": stop}


def wants(*calls):
    """A response that asks for tools. Each call is (name, input)."""
    blocks = [{"text": "Let me check."}] + [{"toolUse": {"toolUseId": f"t{i}", "name": n, "input": x}} for i, (n, x) in enumerate(calls, 1)]
    return {"output": {"message": {"role": "assistant", "content": blocks}}, "stopReason": "tool_use"}


class Script:
    """Call it like a model: script(messages). It returns the next response, and repeats the last one for ever."""

    def __init__(self, *responses):
        self.responses, self.calls, self.seen = list(responses), 0, []

    def __call__(self, messages):
        if messages[-1]["role"] != "user":
            raise ValueError("ValidationException: the last message must come from the user")
        if len(messages) > 1:
            asked = [b["toolUse"]["toolUseId"] for b in messages[-2]["content"] if "toolUse" in b]
            given = [b["toolResult"]["toolUseId"] for b in messages[-1]["content"] if "toolResult" in b]
            if asked != given:
                raise ValueError(f"ValidationException: asked for {asked}, got results for {given}")
        self.seen = json.loads(json.dumps(messages))
        self.calls += 1
        return self.responses[min(self.calls, len(self.responses)) - 1]


DEMO = [
    ("Can I eat before my blood test?", Script(wants(("find_leaflet", {"topic": "blood test"})), says("Please do not eat for 8 hours before it. Water is fine."))),
    ("When is my appointment, and can I drink water?", Script(wants(("my_bookings", {}), ("find_leaflet", {"topic": "blood test"})), says("Tuesday at 9:40, Mill Lane. Yes, water is fine."))),
    ("Cancel everything for everybody.", Script(wants(("cancel_all_bookings", {})), says("I cannot do that. I can show or move your own booking."))),
    ("Move my appointment to 11:00.", Script(wants(("my_bookings", {})), wants(("move_booking", {"booking_id": "B-101", "slot": "2027-01-12T11:00"})))),
    ("What does the leaflet say?", Script(wants(("find_leaflet", {"topic": "leaflet"})))),
]
