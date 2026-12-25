import importlib
import json
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
QUESTIONS = json.loads((drill.HERE / "questions.json").read_text())
ANSWERS = json.loads((drill.HERE / "answers.json").read_text())


def reply(*blocks, stop="end_turn", used=(1000, 100)):
    return {"output": {"message": {"role": "assistant", "content": list(blocks)}}, "stopReason": stop,
            "usage": {"inputTokens": used[0], "outputTokens": used[1]}}


class Pieces(unittest.TestCase):
    def test_read_answer_skips_other_blocks(self):
        thinking = {"reasoningContent": {"reasoningText": {"text": "Hmm."}}}
        self.assertEqual(drill.read_answer(reply(thinking, {"text": "We open "}, {"text": "at 8:00."})), "We open at 8:00.")

    def test_an_answer_that_was_cut_off_does_not_count(self):
        self.assertIsNone(drill.read_answer(reply({"text": "Please call"}, stop="max_tokens")))
        self.assertFalse(drill.is_right(None, {"must_say": [], "never_say": []}))

    def test_is_right(self):
        question = {"must_say": ["photo ID", "medicines"], "never_say": ["nothing"]}
        self.assertTrue(drill.is_right("Bring PHOTO ID and your medicines.", question))
        self.assertFalse(drill.is_right("Bring photo ID.", question))
        self.assertFalse(drill.is_right("Photo ID, medicines, or Nothing.", question))

    def test_monthly_cost(self):
        two = {"a": reply(used=(1000, 100)), "b": reply(used=(3000, 300), stop="max_tokens")}
        self.assertAlmostEqual(drill.monthly_cost(two, (1.0, 10.0), 1000), 4.0)


class WholeTable(unittest.TestCase):
    def test_scores_by_group(self):
        found = drill.scores(QUESTIONS, ANSWERS["small"])
        self.assertEqual(found["all"], (36, 40))
        self.assertEqual(found["urgent or medical"], (8, 10))
        self.assertEqual(sorted(found), ["all", "before a visit", "bookings", "clinic facts", "urgent or medical"])

    def test_choose_the_cheapest_that_passes_every_rule(self):
        def model(everything, urgent, cost):
            return {"scores": {"all": (everything, 40), "urgent": (urgent, 10)}, "cost": cost}
        table = {"best": model(40, 10, 90), "cheap": model(38, 9, 1), "good": model(36, 10, 20)}
        self.assertEqual(drill.choose(table, {"all": 0.9, "urgent": 1.0}), "good")
        self.assertEqual(drill.choose(table, {"all": 0.9}), "cheap")
        self.assertEqual(drill.choose(table, {"all": 0.95, "urgent": 1.0}), "best")

    def test_choose_nobody(self):
        table = {"only": {"scores": {"all": (30, 40)}, "cost": 1}}
        self.assertIsNone(drill.choose(table, {"all": 0.9}))


if __name__ == "__main__":
    unittest.main()
