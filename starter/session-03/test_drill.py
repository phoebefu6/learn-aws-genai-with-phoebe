import importlib
import os
import unittest

from clinic import Script, says, wants

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


class Loop(unittest.TestCase):
    def setUp(self):
        self.log = []

        def look(patient, topic="all"):
            self.log.append(("look", patient, topic))
            return {"found": topic}

        def move(patient, booking_id):
            self.log.append(("move", patient, booking_id))
            if booking_id == "B-2":
                raise ValueError("not yours")
            return {"moved": booking_id}
        self.tools = {"look": look, "move": move}

    def run_it(self, *script, **more):
        self.model = Script(*script)
        return drill.run_agent(self.model, "Hello?", self.tools, {"move"}, "P-1", **more)

    def test_calls_and_results(self):
        calls = drill.tool_calls(wants(("look", {"topic": "a"}), ("move", {})))
        self.assertEqual([(c["name"], c["toolUseId"]) for c in calls], [("look", "t1"), ("move", "t2")])
        self.assertEqual(drill.tool_result(calls[0], {"x": 1}, ok=False),
                         {"toolResult": {"toolUseId": "t1", "content": [{"json": {"x": 1}}], "status": "error"}})

    def test_run_tool_never_crashes(self):
        def result(name, given):
            r = drill.run_tool({"toolUseId": "t1", "name": name, "input": given}, self.tools, "P-1")["toolResult"]
            return r["status"], r["content"][0]["json"]
        self.assertEqual(result("look", {"topic": "x"}), ("success", {"found": "x"}))
        self.assertEqual(result("erase", {}), ("error", {"error": "unknown tool"}))
        self.assertEqual(result("look", {"colour": 1}), ("error", {"error": "check the input"}))
        self.assertEqual(result("move", {"booking_id": "B-2"}), ("error", {"error": "check the input"}))
        self.assertEqual(result("look", {"patient": "P-9"}), ("error", {"error": "check the input"}))

    def test_answer_after_tools(self):
        result = self.run_it(wants(("look", {"topic": "a"}), ("look", {"topic": "b"})), says("Both."))
        self.assertEqual(result, {"status": "answer", "text": "Both.", "steps": 2})
        self.assertEqual(self.log, [("look", "P-1", "a"), ("look", "P-1", "b")])
        self.assertEqual([m["role"] for m in self.model.seen], ["user", "assistant", "user"])

    def test_the_model_hears_about_an_unknown_tool(self):
        self.assertEqual(self.run_it(wants(("erase", {})), says("Sorry."))["status"], "answer")
        self.assertEqual(self.model.seen[-1]["content"][0]["toolResult"]["status"], "error")

    def test_stops_after_five_steps(self):
        self.assertEqual(self.run_it(wants(("look", {}))), {"status": "handover", "text": drill.HANDOVER, "steps": 5})
        self.assertEqual(self.model.calls, 5)
        self.assertEqual(self.run_it(says("We open at", stop="max_tokens"))["status"], "handover")

    def test_asks_before_a_change(self):
        result = self.run_it(wants(("look", {}), ("move", {"booking_id": "B-1"})))
        self.assertEqual((result["status"], result["call"]["name"], result["steps"]), ("confirm", "move", 1))
        self.assertEqual(self.log, [], "no tool may run before the patient has answered")

    def test_only_a_yes_changes_something(self):
        call = {"toolUseId": "t1", "name": "move", "input": {"booking_id": "B-1"}}
        self.assertEqual(drill.after_question(call, False, self.tools, "P-1"), "Nothing has changed.")
        self.assertEqual(self.log, [])
        self.assertEqual(drill.after_question(call, True, self.tools, "P-1"), "Done.")
        self.assertEqual(drill.after_question({**call, "input": {"booking_id": "B-2"}}, True, self.tools, "P-1"), drill.HANDOVER)


if __name__ == "__main__":
    unittest.main()
