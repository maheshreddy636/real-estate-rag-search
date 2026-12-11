"""Score the rental search against the bundled, human-readable relevance judgments."""
import argparse
import json
from pathlib import Path

from .search import SearchIndex, load_listings

ROOT = Path(__file__).resolve().parents[1]


def score_query(retrieved, relevant):
    if not relevant:
        return {"correct_empty": not retrieved}
    hits = [rank for rank, key in enumerate(retrieved, 1) if key in relevant]
    return {"reciprocal_rank": 1 / hits[0] if hits else 0,
            "recall": len(set(retrieved) & set(relevant)) / len(relevant)}


def evaluate(cases, listings, limit, require_all=False):
    if limit < 1:
        raise ValueError("Choose a positive result limit.")
    known = {item.id for item in listings}
    index = SearchIndex(listings)
    results = []
    for case in cases:
        relevant = case["relevant"]
        if set(relevant) - known or len(relevant) != len(set(relevant)):
            raise ValueError(f"Unknown or repeated listing ID for {case['query']!r}.")
        hits = index.search(case["query"], **case.get("filters", {}), limit=limit, require_all=require_all)
        retrieved = [hit["id"] for hit in hits]
        results.append({**case, "retrieved": retrieved, **score_query(retrieved, relevant)})
    positive = [r for r in results if r["relevant"]]
    empty = [r for r in results if not r["relevant"]]
    return {
        "limit": limit, "require_all": require_all, "answerable": len(positive), "unanswerable": len(empty),
        "mean_reciprocal_rank": sum(r["reciprocal_rank"] for r in positive) / len(positive) if positive else None,
        "mean_recall": sum(r["recall"] for r in positive) / len(positive) if positive else None,
        "correct_empty": sum(r["correct_empty"] for r in empty), "results": results,
    }


def markdown(report):
    k = report["limit"]
    mode = "All search words" if report["require_all"] else "Any search word"
    lines = ["# Rental search evaluation", "", f"Matching mode: {mode}.", "",
             f"Each query runs against the six bundled listings with a result limit of {k}. "
             "The expected IDs in [queries.json](queries.json) describe which listings satisfy "
             "the entire request, including its filters.", "",
             "| Measure | Result |", "| --- | ---: |"]
    for label, key in [(f"Mean reciprocal rank at {k}", "mean_reciprocal_rank"),
                       (f"Mean recall at {k}", "mean_recall")]:
        value = report[key]
        lines.append(f"| {label} | " + ("n/a" if value is None else f"{value:.3f}") + " |")
    lines += [f"| Correct empty results | {report['correct_empty']} / {report['unanswerable']} |", "",
              f"The first two measures average over {report['answerable']} answerable queries. "
              "Reciprocal rank rewards placing the first relevant listing near the top. "
              "Recall is the fraction of expected listings retrieved. Queries without a relevant "
              "listing are scored separately.", "",
              "| Query | Filters | Expected IDs | Retrieved in order |",
              "| --- | --- | --- | --- |"]
    for row in report["results"]:
        filters = ", ".join(f"{key}={value}" for key, value in row.get("filters", {}).items())
        expected = ", ".join(row["relevant"]) or "∅"
        retrieved = ", ".join(row["retrieved"]) or "∅"
        lines.append(f"| {row['query']} | {filters or '—'} | {expected} | {retrieved} |")
    lines += ["", "Two cases probe synonyms. The descriptions use *lift* and *pets*, while the "
              "queries use *elevator* and *allows dogs*. The private-garden case checks whether "
              "the source explicitly says a garden is private. A shared or fenced garden alone "
              "does not establish that. These hand-written cases describe this catalogue only.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--all-words", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    cases = json.loads((ROOT / "evaluation/queries.json").read_text(encoding="utf-8"))
    try:
        report = evaluate(cases, load_listings(ROOT / "data/listings.json"), args.limit, require_all=args.all_words)
    except ValueError as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(markdown(report), end="")


if __name__ == "__main__":
    main()
