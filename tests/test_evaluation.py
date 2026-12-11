import json
import unittest

from src.evaluate import ROOT, evaluate, markdown, score_query
from src.search import load_listings


class RetrievalEvaluationTests(unittest.TestCase):
    def test_rank_recall_and_empty_cases_have_distinct_denominators(self):
        self.assertEqual(score_query(["X", "B"], ["A", "B"]),
                         {"reciprocal_rank": 0.5, "recall": 0.5})
        self.assertEqual(score_query([], ["A"]), {"reciprocal_rank": 0, "recall": 0})
        self.assertEqual(score_query([], []), {"correct_empty": True})
        self.assertEqual(score_query(["X"], []), {"correct_empty": False})

    def test_limit_changes_coverage_and_misses_contribute_zero(self):
        cases = [{"query": "garden", "relevant": ["CBE-01", "CBE-03"]},
                 {"query": "nonsense", "relevant": ["BLR-01"]},
                 {"query": "submarine", "relevant": []}]
        report = evaluate(cases, load_listings(ROOT / "data/listings.json"), 1)
        self.assertEqual(report["mean_recall"], 0.25)
        self.assertEqual(report["mean_reciprocal_rank"], 0.5)
        self.assertEqual(report["correct_empty"], 1)

    def test_report_can_be_reproduced(self):
        cases = json.loads((ROOT / "evaluation/queries.json").read_text())
        listings = load_listings(ROOT / "data/listings.json")
        for require_all, filename in [(False, "README.md"), (True, "all-words.md")]:
            with self.subTest(require_all=require_all):
                result = evaluate(cases, listings, 3, require_all=require_all)
                self.assertEqual(markdown(result), (ROOT / "evaluation" / filename).read_text())
