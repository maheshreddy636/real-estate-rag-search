"""Export the shared BM25 index for the static GitHub Pages demo."""
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .search import STOP_WORDS, SearchIndex, load_listings, sentences, tokens

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "listings.json"
DESTINATION = ROOT / "docs" / "index-data.json"


def build_demo_index(listings):
    index = SearchIndex(listings)
    # JavaScript provides lowercase conversion but no Unicode casefold function.
    # Export only characters for which case folding needs a different mapping.
    casefold = {}
    for code in range(sys.maxunicode + 1):
        char = chr(code)
        if char.lower() != char.casefold():
            casefold[char] = char.casefold()
    records = []
    for listing, weights in zip(index.listings, index.term_weights):
        records.append({
            **asdict(listing),
            "weights": weights,
            "sentences": [
                {"text": sentence, "terms": sorted(set(tokens(sentence)))}
                for sentence in sentences(listing.description)
            ],
        })
    return {"stop_words": sorted(STOP_WORDS), "casefold": casefold, "listings": records}


if __name__ == "__main__":
    data = build_demo_index(load_listings(SOURCE))
    DESTINATION.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
