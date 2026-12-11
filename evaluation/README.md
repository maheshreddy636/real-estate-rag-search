# Rental search evaluation

Matching mode: Any search word.

Each query runs against the six bundled listings with a result limit of 3. The expected IDs in [queries.json](queries.json) describe which listings satisfy the entire request, including its filters.

| Measure | Result |
| --- | ---: |
| Mean reciprocal rank at 3 | 0.833 |
| Mean recall at 3 | 0.833 |
| Correct empty results | 3 / 4 |

The first two measures average over 12 answerable queries. Reciprocal rank rewards placing the first relevant listing near the top. Recall is the fraction of expected listings retrieved. Queries without a relevant listing are scored separately.

| Query | Filters | Expected IDs | Retrieved in order |
| --- | --- | --- | --- |
| balcony | — | CBE-01, BLR-02 | BLR-02, CBE-01 |
| bicycle parking | — | CBE-01, BLR-02 | BLR-02, CBE-01, CBE-03 |
| station | — | CBE-02, BLR-01 | CBE-02, BLR-01 |
| garden | — | CBE-01, CBE-03 | CBE-03, CBE-01 |
| covered parking | — | CBE-03 | CBE-03, CBE-01, BLR-02 |
| private terrace | — | CHE-01 | CHE-01 |
| desk by the window | — | CBE-02 | CBE-02 |
| lift | city=Bengaluru | BLR-01 | BLR-01 |
| garden | bedrooms=2, max_rent=18000 | CBE-01 | CBE-01 |
| balcony | city=Bengaluru, max_rent=30000 | BLR-02 | BLR-02 |
| elevator | — | BLR-01 | ∅ |
| allows dogs | — | CBE-03 | ∅ |
| swimming pool | — | ∅ | ∅ |
| garden | max_rent=17999 | ∅ | ∅ |
| terrace | city=Coimbatore | ∅ | ∅ |
| private garden | — | ∅ | CHE-01, CBE-03, CBE-01 |

Two cases probe synonyms. The descriptions use *lift* and *pets*, while the queries use *elevator* and *allows dogs*. The private-garden case checks whether the source explicitly says a garden is private. A shared or fenced garden alone does not establish that. These hand-written cases describe this catalogue only.
