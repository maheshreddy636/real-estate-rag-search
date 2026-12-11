"""Search the bundled catalogue from the terminal."""
import argparse
import json
from pathlib import Path

from .search import SearchIndex, load_listings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="Words describing a location or feature")
    parser.add_argument("--city", help="Exact city name, ignoring case")
    parser.add_argument("--max-rent", type=int, help="Inclusive monthly budget in INR")
    parser.add_argument("--bedrooms", type=int, help="Exact bedroom count")
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument("--all-words", action="store_true", help="Require every search word after stop-word removal")
    parser.add_argument("--json", action="store_true", help="Emit a JSON array")
    parser.add_argument("--data", type=Path, default=Path(__file__).resolve().parents[1] / "data/listings.json")
    args = parser.parse_args()
    if args.limit < 1 or any(n is not None and n < 0 for n in (args.bedrooms, args.max_rent)):
        parser.error("Use a positive result limit and non-negative numeric filters.")
    try:
        index = SearchIndex(load_listings(args.data))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    hits = index.search(args.query, city=args.city, max_rent=args.max_rent,
                        bedrooms=args.bedrooms, limit=args.limit, require_all=args.all_words)
    if args.json:
        print(json.dumps(hits, indent=2, ensure_ascii=False))
    elif not hits:
        print("No matching listings.")
    else:
        for hit in hits:
            print(f"[{hit['id']}] {hit['name']} · {hit['city']} · {hit['bedrooms']} bed · INR {hit['rent_inr']:,}/month")
            print(f"  {hit['evidence']}")


if __name__ == "__main__":
    main()
