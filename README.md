# Rental listing search

Find a rental by feature, city, bedroom count, and monthly budget. Each result quotes one sentence from its listing so you can see what matched. The bundled catalogue contains six fictional rentals in Coimbatore, Bengaluru, and Chennai.

## Try a search

From the repository root, run the following with Python 3.9 or newer. The project uses the standard library and runs offline.

```sh
python -m src.app "garden" --city Coimbatore --bedrooms 2 --max-rent 18000
```

```text
[CBE-01] Courtyard Flat · Coimbatore · 2 bed · INR 18,000/month
  A covered balcony looks onto the shared garden.
```

Use `--json` for machine-readable output, `--limit` to change the result count, or `--data path/to/listings.json` to supply a catalogue in the [sample format](data/listings.json). Use the numeric flags for constraints such as a budget or bedroom count.

## How matching works

BM25 ranks words from each listing’s name, city, and description. City, rent, and bedroom filters restrict eligibility. The result includes the description sentence with the most matching query terms. This is an extractive retrieval baseline for experimenting with RAG. It has no language-model or live listings dependency. Synonyms and negation can change what a reader means without producing the expected keyword match.

## Verify

```sh
python -m unittest discover -s tests -v
```

The tests cover ranking, budget boundaries, exact quotations, tie-breaking, missing matches, malformed catalogues, and JSON output. [Implementation notes](docs/architecture.md)
