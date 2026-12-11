# Retrieval design

The command line loads a UTF-8 JSON array into an in-memory index. Each row has a unique string ID, name, city, description, integer bedroom count, and integer monthly rent in INR.

1. **Index.** Tokenize the name, city, and description with Unicode-aware case folding. Count terms per document and compute inverse document frequencies across the whole catalogue.
2. **Retrieve.** Apply structured filters and rank matching documents with BM25 (`k1 = 1.2`, `b = 0.75`). Require at least one matching term. Break score ties by listing ID.
3. **Quote.** Choose the full description sentence with the most distinct query terms. Ties select the earliest sentence. A match on city or name alone returns the first description sentence.
4. **Return.** Emit text or JSON with the listing ID, name, city, bedrooms, rent, and evidence.

A query scans the catalogue once before sorting the matching candidates. For the six-row fixture, the linear scan keeps the ranking logic easy to inspect. The data is illustrative. To evaluate on a larger catalogue, use separately labelled queries and measure retrieval quality before changing the algorithm.
