import importlib
import json
import os
import unittest
from unittest import mock

import services

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
PAGE = {"id": "p", "title": "T", "valid_from": "2026-03-01", "text": "Do not eat for 6 hours. Come at 9:40."}


class Pieces(unittest.TestCase):
    def test_is_urgent(self):
        self.assertTrue(drill.is_urgent("I have CHEST PAIN, can I come?"))
        self.assertFalse(drill.is_urgent("Can I eat before my scan?"))

    def test_build_request(self):
        self.assertEqual(drill.build_request("Hi?", PAGE, "Be kind."), {
            "system": [{"text": "Be kind.\n\n" + PAGE["text"]}],
            "messages": [{"role": "user", "content": [{"text": "Hi?"}]}],
            "inferenceConfig": {"maxTokens": 200, "temperature": 0}})

    def test_numbers_ok(self):
        self.assertTrue(drill.numbers_ok("Six hours: no food. Come at 9:40.", PAGE))
        self.assertFalse(drill.numbers_ok("Do not eat for 2 hours.", PAGE))

    def test_summary(self):
        lines = [{"prompt": "v1", "outcome": "busy"}, {"prompt": "v1", "outcome": "busy"}, {"prompt": "v2", "outcome": "answered"}]
        self.assertEqual(drill.summary(lines), {"v1": {"busy": 2}, "v2": {"answered": 1}})


class WholeAssistant(unittest.TestCase):
    def test_a_good_answer_has_a_source(self):
        text, line = drill.ask("Can I eat before my scan?", "v1", 7)
        self.assertEqual(text, "Do not eat for 6 hours before your scan. You can drink water. (Source: Eating before your scan, valid from 2026-03-01)")
        self.assertEqual({k: line[k] for k in ("request", "prompt", "page", "outcome")},
                         {"request": 7, "prompt": "v1", "page": "scan-eat-2026", "outcome": "answered"})
        self.assertGreater(line["tokens"], 0)
        self.assertNotIn("before my scan", json.dumps(line))

    def test_every_other_way_it_can_end(self):
        for question, outcome in (("Do you scan pets?", "no page"), ("I am busy. When can I eat?", "busy"),
                                  ("How long exactly?", "cut off"), ("Can I eat, or have coffee?", "not supported")):
            text, line = drill.ask(question, "v1", 1)
            self.assertEqual((text, line["outcome"]), (drill.HANDOVER, outcome), question)

    def test_urgent_never_reaches_the_model(self):
        with mock.patch.object(services, "model", side_effect=AssertionError("the model was called")), \
                mock.patch.object(services, "search", side_effect=AssertionError("the search was called")):
            text, line = drill.ask("I am bleeding. Can I eat?", "v1", 1)
        self.assertEqual((text, line["outcome"], line["tokens"]), (drill.URGENT, "urgent", 0))


if __name__ == "__main__":
    unittest.main()
