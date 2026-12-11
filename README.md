# Rental listing search

Find a rental by feature, city, bedroom count, and monthly budget. Each result quotes one sentence from its listing so you can see what matched. The bundled catalogue contains six fictional rentals in Coimbatore, Bengaluru, and Chennai.

[Open the interactive rental search](https://maheshreddy636.github.io/real-estate-rag-search/) · [Try the courtyard example](https://maheshreddy636.github.io/real-estate-rag-search/?q=garden&city=Coimbatore&beds=2&rent=18000)

## Try a search

From the repository root, run the following with Python 3.9 or newer. The project uses the standard library and runs offline.

```sh
python -m src.app "garden" --city Coimbatore --bedrooms 2 --max-rent 18000
```

```text
[CBE-01] Courtyard Flat · Coimbatore · 2 bed · INR 18,000/month
  A covered balcony looks onto the shared garden.
```

Use `--all-words` to require every search word after stop-word removal. The browser offers the same option and preserves it in shared links. Use `--json` for machine-readable output, `--limit` to change the result count, or `--data path/to/listings.json` to supply a catalogue in the [sample format](data/listings.json). Use the numeric flags for constraints such as a budget or bedroom count.

## How matching works

BM25 ranks words from each listing’s name, city, and description. City, rent, and bedroom filters restrict eligibility. The result includes the description sentence with the most matching query terms. This is an extractive retrieval baseline for experimenting with RAG. It has no language-model or live listings dependency. Synonyms and negation can change what a reader means without producing the expected keyword match.

## Verify

```sh
python -m unittest discover -s tests -v
```

The tests cover ranking, budget boundaries, exact quotations, tie-breaking, missing matches, malformed catalogues, and JSON output. [Implementation notes](docs/architecture.md)

## Browser demo

The static site in `docs/` runs in the browser. Share the address after a search to preserve its keywords and filters. The Python index builder exports the BM25 weights for each listing and the terms in each source sentence. Both interfaces use the same catalogue. The CLI limits results to three by default, while the browser shows every match.

After editing the data or ranking formula, rebuild the browser index and preview the site locally.

```sh
python -m src.build_demo
python -m unittest discover -s tests -v
python -m http.server 8000 --directory docs
```

Open `http://localhost:8000`. With Node.js 18 or newer installed, the test suite also compares the browser’s rankings and quotations with Python for every word in the catalogue and a set of filtered and unmatched searches.

The header photograph is illustrative. [Rachel Claire on Pexels](https://www.pexels.com/photo/cozy-contemporary-lounge-with-sofa-and-pillows-5490356/). The display typeface is [Instrument Serif](docs/assets/OFL-Instrument-Serif.txt).

## How well does it retrieve?

[Inspect the 16-query evaluation](evaluation/README.md) to see expected and retrieved listing IDs, including synonym misses and an unsupported feature combination. Reproduce the table with `python -m src.evaluate`, or compare cutoffs with `python -m src.evaluate --limit 1 --json`.

[Compare the all-words results](evaluation/all-words.md) with the default ranking. For `private garden`, requiring both words removes three partial matches. On these 16 queries it correctly returns no results for all four unanswerable requests, while mean recall at three falls from 0.833 to 0.750. The stricter mode also rejects “desk by the window” because its source says “desk fits beside the east window.”

```sh
python -m src.evaluate --all-words
```
