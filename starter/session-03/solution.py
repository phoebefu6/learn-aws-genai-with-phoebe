"""Session 3 drill: write the loop behind an assistant that can act.

clinic.py holds three tools and a model that follows a script, so every run is the same and costs nothing.
The messages have the shape of Bedrock's Converse request, so your loop also works with a real model.

One worked answer. Try drill.py first. To run the tests against this file:
    DRILL=solution python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

from typing import Callable

from clinic import ASK_FIRST, DEMO, TOOLS

HANDOVER = "I cannot finish this. Please call reception: 555-0100."


def tool_calls(response: dict) -> list[dict]:
    """The tools the model asks for: the value of each "toolUse" block, in order. Skip the text blocks.

    The blocks are in response["output"]["message"]["content"]. Each value has toolUseId, name and input.
    """
    return [block["toolUse"] for block in response["output"]["message"]["content"] if "toolUse" in block]


def tool_result(call: dict, data: dict, ok: bool = True) -> dict:
    """One answer to one call, in the shape Bedrock expects:

    {"toolResult": {"toolUseId": ..., "content": [{"json": data}], "status": "success" or "error"}}
    """
    return {"toolResult": {"toolUseId": call["toolUseId"], "content": [{"json": data}], "status": "success" if ok else "error"}}


def run_tool(call: dict, tools: dict, patient: str) -> dict:
    """Run one tool and return its tool_result. The patient comes from the sign-in, never from the model.

    Call the tool as tools[name](patient, **input). Give the model an error result, and do not crash, when:
    the name is not in tools:            {"error": "unknown tool"}
    the tool raises TypeError or ValueError:  {"error": "check the input"}
    """
    if call["name"] not in tools:
        return tool_result(call, {"error": "unknown tool"}, ok=False)
    try:
        return tool_result(call, tools[call["name"]](patient, **call["input"]))
    except (TypeError, ValueError):
        return tool_result(call, {"error": "check the input"}, ok=False)


def run_agent(model: Callable, question: str, tools: dict, ask_first: set, patient: str, max_steps: int = 5) -> dict:
    """Ask the model, run the tools it wants, and give it the results, until it has an answer.

    One step is one call to model(messages). Return one of these, with "steps" as the number of steps used:
    {"status": "answer", "text": ..., "steps": n}     stopReason is "end_turn": the text blocks, joined
    {"status": "confirm", "call": ..., "steps": n}    a tool in ask_first: stop, and run no tool from this response
    {"status": "handover", "text": HANDOVER, "steps": n}   any other stopReason, or max_steps used up

    Add the model's message to messages, then ONE user message with the results of all its calls.
    """
    messages = [{"role": "user", "content": [{"text": question}]}]
    for step in range(1, max_steps + 1):
        response = model(messages)
        message = response["output"]["message"]
        if response["stopReason"] == "end_turn":
            return {"status": "answer", "text": "".join(b["text"] for b in message["content"] if "text" in b), "steps": step}
        if response["stopReason"] != "tool_use":
            return {"status": "handover", "text": HANDOVER, "steps": step}
        calls = tool_calls(response)
        for call in calls:
            if call["name"] in ask_first:
                return {"status": "confirm", "call": call, "steps": step}
        messages.append(message)
        messages.append({"role": "user", "content": [run_tool(call, tools, patient) for call in calls]})
    return {"status": "handover", "text": HANDOVER, "steps": max_steps}


def after_question(call: dict, said_yes: bool, tools: dict, patient: str) -> str:
    """The patient has answered our yes-or-no question. Only a yes runs the tool. No model is involved.

    "Done."                 the tool worked
    "Nothing has changed."  the patient said no
    HANDOVER                the patient said yes, but the tool failed
    """
    if not said_yes:
        return "Nothing has changed."
    worked = run_tool(call, tools, patient)["toolResult"]["status"] == "success"
    return "Done." if worked else HANDOVER


if __name__ == "__main__":
    for question, model in DEMO:
        result = run_agent(model, question, TOOLS, ASK_FIRST, "P-1")
        print(f"Patient: {question}")
        if result["status"] == "confirm":
            call = result["call"]
            print(f"  confirm after {result['steps']} steps: {call['name']} {call['input']['booking_id']} to {call['input']['slot']}")
            print(f"  patient says no:  {after_question(call, False, TOOLS, 'P-1')}")
            print(f"  patient says yes: {after_question(call, True, TOOLS, 'P-1')}")
        else:
            print(f"  {result['status']} after {result['steps']} steps: {result['text']}")
