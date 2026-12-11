// BM25 weights and sentence terms come from the Python index builder.
export function search(index, query, { city = "", bedrooms = null, maxRent = null, requireAll = false } = {}) {
  const folded = Array.from(query, char => index.casefold[char] ?? char.toLowerCase()).join("");
  const words = folded.match(/[\p{L}\p{N}]+/gu) ?? [];
  const terms = [...new Set(words.filter(word => !index.stop_words.includes(word)))].sort();
  const hits = [];

  for (const row of index.listings) {
    if (city && city.toLowerCase() !== row.city.toLowerCase()) continue;
    if (bedrooms !== null && row.bedrooms !== bedrooms) continue;
    if (maxRent !== null && row.rent_inr > maxRent) continue;

    if (requireAll && !terms.every(term => Object.hasOwn(row.weights, term))) continue;
    let score = 0;
    for (const term of terms) {
      if (Object.hasOwn(row.weights, term)) score += row.weights[term];
    }
    if (score === 0) continue;

    let bestOverlap = -1;
    let evidence = "";
    for (const sentence of row.sentences) {
      const overlap = terms.filter(term => sentence.terms.includes(term)).length;
      if (overlap > bestOverlap) {
        evidence = sentence.text;
        bestOverlap = overlap;
      }
    }
    hits.push({ row, score, evidence });
  }
  return hits.sort((a, b) => b.score - a.score || (a.row.id < b.row.id ? -1 : 1));
}
