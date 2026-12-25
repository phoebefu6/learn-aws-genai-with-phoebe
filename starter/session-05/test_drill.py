import importlib
import json
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
RESULTS = json.loads((drill.HERE / "results.json").read_text())


def rows(group, both=0, fixed=0, broken=0, neither=0):
    kinds = [(True, True)] * both + [(False, True)] * fixed + [(True, False)] * broken + [(False, False)] * neither
    return [{"id": f"{group}{i}", "group": group, "old": a, "new": b} for i, (a, b) in enumerate(kinds)]


class Pieces(unittest.TestCase):
    def test_right_share(self):
        self.assertEqual(drill.right_share(rows("a", both=2, fixed=1, neither=1), "old"), 0.5)
        self.assertEqual(drill.right_share(rows("a", both=2, fixed=1, neither=1), "new"), 0.75)

    def test_by_group(self):
        found = drill.by_group(rows("b", both=2) + rows("a", both=1) + rows("b", fixed=1))
        self.assertEqual([(name, len(r)) for name, r in found.items()], [("b", 3), ("a", 1)])

    def test_changed(self):
        self.assertEqual(drill.changed(rows("a", both=1, fixed=1, broken=2)), (["a1"], ["a2", "a3"]))

    def test_look_at(self):
        results = rows("fine", both=39, broken=1) + rows("worse", both=8, broken=2) + rows("few", broken=9)
        self.assertEqual(drill.look_at(results), {"worse": "worse", "few": "too few to judge"})


class Decision(unittest.TestCase):
    def test_release(self):
        self.assertEqual(drill.decide(rows("a", both=15, fixed=5) + rows("few", broken=1), {"a"}), (True, []))

    def test_reasons_in_order(self):
        results = rows("a", both=10, fixed=1) + rows("sick", both=30, broken=1) + rows("old", both=8, broken=2)
        self.assertEqual(drill.decide(results, {"sick"}), (False, ["not better overall", "worse for: old", "broke something in: sick"]))

    def test_the_real_results(self):
        self.assertGreater(drill.right_share(RESULTS, "new"), drill.right_share(RESULTS, "old"))
        self.assertEqual(drill.decide(RESULTS, drill.MUST_NOT_BREAK), (False, ["worse for: written in Spanish"]))


if __name__ == "__main__":
    unittest.main()
