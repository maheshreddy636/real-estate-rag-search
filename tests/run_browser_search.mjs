import { readFileSync } from "node:fs";
import { search } from "../docs/search.mjs";

const index = JSON.parse(readFileSync(new URL("../docs/index-data.json", import.meta.url), "utf8"));
const cases = JSON.parse(readFileSync(0, "utf8"));
const results = cases.map(({ query, ...filters }) =>
  search(index, query, filters).map(hit => [hit.row.id, hit.evidence]));
console.log(JSON.stringify(results));
