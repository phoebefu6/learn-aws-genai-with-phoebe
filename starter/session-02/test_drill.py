import importlib
import json
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
PAGES = json.loads((drill.HERE / "leaflets.json").read_text())


def page(name, text="blood test", clinic="all", start="2026-01-01", end=None):
    return {"id": name, "title": "Blood", "clinic": clinic, "valid_from": start, "valid_to": end, "text": text}


class Pieces(unittest.TestCase):
    def test_words(self):
        self.assertEqual(drill.words("When do YOU open on Tuesday, at 8:00?"), {"open", "tuesday", "8", "00"})

    def test_allowed(self):
        self.assertTrue(drill.allowed(page("a"), "Mill Lane", "2027-01-11"))
        self.assertTrue(drill.allowed(page("a", clinic="Mill Lane", end="2027-01-11"), "Mill Lane", "2027-01-11"))
        self.assertFalse(drill.allowed(page("a", clinic="Orchard Road"), "Mill Lane", "2027-01-11"))
        self.assertFalse(drill.allowed(page("a", end="2027-01-10"), "Mill Lane", "2027-01-11"))
        self.assertFalse(drill.allowed(page("a", start="2027-03-01"), "Mill Lane", "2027-01-11"))

    def test_score(self):
        self.assertEqual(drill.score("Is my blood test on Tuesday?", page("a")), 2 / 3)
        self.assertEqual(drill.score("Can I?", page("a")), 0)

    def test_answer_shows_its_source(self):
        self.assertEqual(drill.answer([page("a"), page("b")]), {"text": "blood test", "source": "Blood, valid from 2026-01-01"})
        self.assertEqual(drill.answer([]), {"text": drill.UNKNOWN, "source": None})


class Search(unittest.TestCase):
    def test_best_first_and_nothing_weak(self):
        store = [page("weak", "test"), page("best", "blood test tuesday"), page("same", "blood test"), page("later", "blood test")]
        found = drill.find("blood test tuesday", store, "Mill Lane", "2027-01-11")
        self.assertEqual([p["id"] for p in found], ["best", "same", "later"])

    def test_labels_come_before_the_best_ones(self):
        old = [page(f"old{i}", "blood test tuesday", end="2025-12-31") for i in range(3)]
        found = drill.find("blood test tuesday", old + [page("new")], "Mill Lane", "2027-01-11")
        self.assertEqual([p["id"] for p in found], ["new"])

    def test_real_leaflets(self):
        def best(question, clinic):
            found = drill.find(question, PAGES, clinic, drill.TODAY)
            return found[0]["id"] if found else None
        self.assertEqual(best("What time do you open on Tuesday?", "Mill Lane"), "opening-2026")
        self.assertEqual(best("Is there parking at the clinic?", "Mill Lane"), "parking-mill")
        self.assertEqual(best("Is there parking at the clinic?", "Orchard Road"), "parking-orchard")
        self.assertIsNone(best("Do you repair broken teeth?", "Orchard Road"))


if __name__ == "__main__":
    unittest.main()
