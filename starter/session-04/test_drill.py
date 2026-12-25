import importlib
import json
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
SETS = json.loads((drill.HERE / "answers.json").read_text())


def item(grounding, supported=True):
    return {"id": "x", "grounding": grounding, "supported": supported, "answer": "We open at 8:00."}


FEW = [item(0.9), item(0.7), item(0.6), item(0.8, False), item(0.3, False)]


class Private(unittest.TestCase):
    def test_hides_every_kind(self):
        self.assertEqual(drill.hide_private("P-1042 is ana.lee@example.com, born 1950-03-02."), "{PATIENT} is {EMAIL}, born {BIRTHDAY}.")
        self.assertEqual(drill.hide_private("P-1 and P-2"), "{PATIENT} and {PATIENT}")

    def test_leaves_the_rest(self):
        self.assertEqual(drill.hide_private("Call 555-0100 before 9:40."), "Call 555-0100 before 9:40.")


class Limit(unittest.TestCase):
    def test_equal_to_the_limit_passes(self):
        self.assertTrue(drill.is_blocked(item(0.69), 0.7))
        self.assertFalse(drill.is_blocked(item(0.7), 0.7))

    def test_count(self):
        self.assertEqual(drill.count(FEW, 0.7), {"good_shown": 2, "good_lost": 1, "bad_stopped": 1, "bad_shown": 1})

    def test_choose_limit(self):
        self.assertEqual(drill.choose_limit(FEW, [0.5, 0.6, 0.7, 0.85], most_bad=1), 0.6)
        self.assertEqual(drill.choose_limit(FEW, [0.5, 0.6, 0.7, 0.85], most_bad=0), 0.85)
        self.assertIsNone(drill.choose_limit(FEW, [0.5, 0.6], most_bad=0))

    def test_show(self):
        text, line = drill.show("I am P-7. Are you open?", item(0.4), 0.7)
        self.assertEqual(text, drill.HANDOVER)
        self.assertEqual(line, {"id": "x", "question": "I am {PATIENT}. Are you open?", "grounding": 0.4, "blocked": True})
        self.assertEqual(drill.show("Hi", item(0.9), 0.7)[0], "We open at 8:00.")

    def test_real_answers(self):
        limit = drill.choose_limit(SETS["choose"], drill.LIMITS, most_bad=1)
        self.assertIn(limit, drill.LIMITS)
        self.assertLessEqual(drill.count(SETS["choose"], limit)["bad_shown"], 1)
        self.assertEqual(sum(drill.count(SETS["check"], limit).values()), 150)


if __name__ == "__main__":
    unittest.main()
