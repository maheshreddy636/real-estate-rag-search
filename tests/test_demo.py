import json
import shutil
import subprocess
import unittest

from src.build_demo import DESTINATION, ROOT, SOURCE, build_demo_index
from src.search import SearchIndex, load_listings


class DemoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.listings = load_listings(SOURCE)
        cls.demo = json.loads(DESTINATION.read_text(encoding="utf-8"))

    def test_published_index_is_current(self):
        expected = build_demo_index(self.listings)
        self.assertEqual(len(self.demo["listings"]), len(expected["listings"]))
        self.assertEqual(self.demo["stop_words"], expected["stop_words"])
        for actual, wanted in zip(self.demo["listings"], expected["listings"]):
            self.assertEqual({k: v for k, v in actual.items() if k != "weights"},
                             {k: v for k, v in wanted.items() if k != "weights"})
            self.assertEqual(actual["weights"].keys(), wanted["weights"].keys())
            for term, weight in wanted["weights"].items():
                self.assertAlmostEqual(actual["weights"][term], weight, places=13)
        for char in self.demo["casefold"]:
            self.assertEqual(self.demo["casefold"][char], char.casefold())

    @unittest.skipUnless(shutil.which("node"), "Node.js is required for browser ranking parity")
    def test_browser_matches_python(self):
        index = SearchIndex(self.listings)
        vocabulary = sorted({t for row in index.term_weights for t in row})
        cases = [{"query": term} for term in vocabulary]
        cases.extend([
            {"query": "balcony garden parking"}, {"query": "balcony BALCONY!"},
            {"query": "the and a"}, {"query": "constructor"}, {"query": "ſtation"}, {"query": ""},
            {"query": "garden", "city": "Coimbatore", "bedrooms": 2, "maxRent": 18000},
            {"query": "garden", "city": "Coimbatore", "bedrooms": 2, "maxRent": 17999},
            {"query": "balcony", "city": "Bengaluru"}, {"query": "sea", "maxRent": 0},
        ])
        cases.extend({"query": q, "requireAll": True} for q in [
            "private garden", "the covered parking", "the and", "garden neverindexed",
            "balcony", "garden garden", "covered garden", "ſtation",
        ])
        result = subprocess.run(["node", "tests/run_browser_search.mjs"], cwd=ROOT,
                                input=json.dumps(cases), capture_output=True, text=True, check=True)
        actual = json.loads(result.stdout)
        self.assertEqual(len(actual), len(cases))
        for case, hits in zip(cases, actual):
            with self.subTest(case=case):
                expected = index.search(case["query"], city=case.get("city"), bedrooms=case.get("bedrooms"),
                                        max_rent=case.get("maxRent"), limit=len(self.listings),
                                        require_all=case.get("requireAll", False))
                self.assertEqual(hits, [[item["id"], item["evidence"]] for item in expected])
