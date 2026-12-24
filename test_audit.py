"""Regression tests for the published table and the independent pairing logic."""
import csv
import tempfile
import unittest
from pathlib import Path

from benchmark import DATA, read_runs, transitions
from compare import DEMO, audit, summarize


class EvaluationTests(unittest.TestCase):
    def test_frozen_outcomes(self):
        runs = read_runs()
        self.assertEqual(len(runs), 80)
        self.assertEqual(sum(r[0] for r in runs.values()), 71)
        self.assertEqual(transitions(runs), {(1, 1): 35, (0, 0): 4, (1, 0): 1})

    def test_incomplete_and_duplicate(self):
        rows = DATA.read_text(encoding="utf-8").splitlines()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "subset.csv"
            for subset in (rows[:-1], rows + rows[1:2]):
                path.write_text("\n".join(subset), encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_runs(path)


class PairTests(unittest.TestCase):
    def setUp(self):
        with DEMO.open(encoding="utf-8", newline="") as f:
            self.rows = list(csv.DictReader(f))

    def test_net_zero_can_hide_changes(self):
        r = summarize(audit(self.rows))
        self.assertEqual((r["matched"], r["gains"], r["losses"]), (6, 1, 1))
        self.assertEqual((r["different_start"], r["missing_arm"]), (1, 1))
        self.assertEqual(r["delta_pp"], 0)
        self.assertAlmostEqual(r["changed_fraction"], 1 / 3)

    def test_order_independent(self):
        self.assertEqual(audit(self.rows), audit(reversed(self.rows)))

    def test_positive_and_negative_directions(self):
        self.assertEqual(summarize(audit(self.rows[2:4]))["delta_pp"], -100)
        self.assertEqual(summarize(audit(self.rows[4:6]))["delta_pp"], 100)

    def test_repeated_arm_and_invalid_records(self):
        with self.assertRaises(ValueError):
            audit(self.rows * 2)
        for update in ({"start": ""}, {"success": "2"}, {"arm": "other"}):
            with self.assertRaises(ValueError):
                audit([{**self.rows[0], **update}])

    def test_no_pairs(self):
        with self.assertRaises(ValueError):
            summarize(audit(self.rows[-3:]))


if __name__ == "__main__":
    unittest.main()
