import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.search import Listing, SearchIndex, load_listings

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "data/listings.json"


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.rows = load_listings(CATALOGUE)
        self.index = SearchIndex(self.rows)

    def test_ranked_examples(self):
        for query, expected in [("metro", "BLR-01"), ("railway", "CBE-02"), ("sea terrace", "CHE-01")]:
            with self.subTest(query=query):
                self.assertEqual(self.index.search(query)[0]["id"], expected)

    def test_filtered_hit_quotes_exact_source(self):
        hits = self.index.search("garden", city="COIMBATORE", bedrooms=2, max_rent=18000)
        self.assertEqual([hit["id"] for hit in hits], ["CBE-01"])
        self.assertEqual(hits[0]["evidence"], "A covered balcony looks onto the shared garden.")
        self.assertIn(hits[0]["evidence"], self.rows[0].description)

    def test_no_match(self):
        for query in ("submarine", "the", ""):
            self.assertEqual(self.index.search(query), [])
        self.assertEqual(self.index.search("garden", max_rent=17999, bedrooms=2), [])
        self.assertEqual(SearchIndex([]).search("garden"), [])

    def test_all_words_requires_each_nonstopword(self):
        self.assertEqual(self.index.search("private garden", require_all=True), [])
        self.assertTrue(self.index.search("private garden"))
        self.assertEqual([hit["id"] for hit in self.index.search("the bicycle parking", require_all=True)],
                         ["BLR-02", "CBE-01"])
        self.assertEqual(self.index.search("balcony nowhere", require_all=True), [])

    def test_stable_ties_and_limit(self):
        rows = [Listing(i, "Flat", "City", 2, 100, "With a balcony.") for i in ("B", "A")]
        self.assertEqual(SearchIndex(rows).search("balcony", limit=1)[0]["id"], "A")

    def test_invalid_catalogue(self):
        example = vars(self.rows[0])
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "catalogue.json"
            for rows in ([example, example], [{**example, "rent_inr": -1}], [{}], {}):
                with self.subTest(rows=rows):
                    path.write_text(json.dumps(rows), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_listings(path)

    def test_cli_json(self):
        result = subprocess.run([sys.executable, "-m", "src.app", "railway", "--json"],
                                cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(result.stdout)[0]["id"], "CBE-02")


if __name__ == "__main__":
    unittest.main()
