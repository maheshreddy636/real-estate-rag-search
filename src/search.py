"""Rank fictional rental listings and quote source sentences for the results."""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


STOP_WORDS = frozenset({"a", "an", "and", "are", "for", "in", "is", "of", "the", "to", "with"})


def tokens(text: str) -> list[str]:
    return [word for word in re.findall(r"[^\W_]+", text.casefold()) if word not in STOP_WORDS]


@dataclass(frozen=True)
class Listing:
    id: str
    name: str
    city: str
    bedrooms: int
    rent_inr: int
    description: str


def load_listings(path: Path) -> list[Listing]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        raise ValueError("The catalogue must be a JSON array.")
    listings = []
    seen_ids = set()
    for number, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f"Row {number} must be an object.")
        for key in ("id", "name", "city", "description"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f"Row {number} needs a non-empty {key}.")
        for key in ("bedrooms", "rent_inr"):
            if type(row.get(key)) is not int or row[key] < 0:
                raise ValueError(f"Row {number} needs a non-negative integer for {key}.")
        if row["id"] in seen_ids:
            raise ValueError(f"Duplicate listing ID at row {number}.")
        seen_ids.add(row["id"])
        listings.append(Listing(**{key: row[key] for key in Listing.__dataclass_fields__}))
    return listings


def sentences(description: str) -> list[str]:
    return re.split(r"(?<=[.!?])\s+", description.strip())


def excerpt(description: str, query_terms: set[str]) -> str:
    return max(sentences(description), key=lambda sentence: len(query_terms.intersection(tokens(sentence))))


class SearchIndex:
    """An in-memory BM25 index. Filters do not change corpus statistics."""

    def __init__(self, listings: list[Listing]):
        self.listings = tuple(listings)
        documents = [
            Counter(tokens(f"{item.name} {item.city} {item.description}")) for item in listings
        ]
        lengths = [sum(document.values()) for document in documents]
        mean_length = sum(lengths) / max(len(listings), 1) or 1.0
        frequencies = Counter(term for doc in documents for term in doc)
        idf = {
            term: math.log1p((len(listings) - count + 0.5) / (count + 0.5))
            for term, count in frequencies.items()
        }

        # Single-term contributions are independent of the query and can be shared
        # by both the CLI and the prebuilt index for the static browser demo.
        self.term_weights = []
        for document, length in zip(documents, lengths):
            normalizer = 1.2 * (0.25 + 0.75 * length / mean_length)
            self.term_weights.append({
                term: idf[term] * count * 2.2 / (count + normalizer)
                for term, count in document.items()
            })

    def search(self, query: str, *, city=None, max_rent=None, bedrooms=None, limit=3, require_all=False):
        terms = set(tokens(query))
        matches = []
        for item, weights in zip(self.listings, self.term_weights):
            if city is not None and item.city.casefold() != city.strip().casefold():
                continue
            if max_rent is not None and item.rent_inr > max_rent:
                continue
            if bedrooms is not None and item.bedrooms != bedrooms:
                continue
            if require_all and not terms.issubset(weights):
                continue
            score = sum(weights[t] for t in sorted(terms.intersection(weights)))
            if score > 0:
                matches.append((score, item))
        matches.sort(key=lambda match: (-match[0], match[1].id))
        return [
            {"id": item.id, "name": item.name, "city": item.city, "bedrooms": item.bedrooms,
             "rent_inr": item.rent_inr, "evidence": excerpt(item.description, terms)}
            for _, item in matches[:limit]
        ]
