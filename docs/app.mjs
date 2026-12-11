import { search } from "./search.mjs";

const form = document.getElementById("filters");
const { q, city, beds, rent, all: allWords } = form.elements;
const list = document.getElementById("list");
const count = document.getElementById("count");
const formatRent = new Intl.NumberFormat("en-IN", { maximumFractionDigits: 0 });
let index;

function element(tag, text, className) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function card({ row, evidence }) {
  const article = element("article", undefined, "listing");
  const head = element("div", undefined, "listing-head");
  const price = element("span", "₹" + formatRent.format(row.rent_inr), "price");
  price.append(element("small", " / month"));
  head.append(element("h3", row.name), price);
  const label = row.bedrooms === 1 ? "bedroom" : "bedrooms";
  const details = element("details", undefined, "details");
  details.append(element("summary", "Read full listing"), element("p", row.description));
  article.append(head, element("p", row.city + " · " + row.bedrooms + " " + label + " · " + row.id, "meta"),
    element("blockquote", evidence), details);
  return article;
}

function readLocation() {
  const args = new URLSearchParams(location.search);
  q.value = (args.get("q") || "balcony").slice(0, 200);
  for (const field of [city, beds]) {
    const value = args.get(field.name);
    field.value = Array.from(field.options).some(option => option.value === value) ? value : "";
  }
  allWords.checked = args.get("all") === "1";
  const amount = args.get("rent");
  rent.value = amount && /^\d+$/.test(amount) && Number.isSafeInteger(Number(amount)) ? amount : "";
}

function showResults() {
  const hits = search(index, q.value, { city: city.value, requireAll: allWords.checked,
    bedrooms: beds.value === "" ? null : Number(beds.value),
    maxRent: rent.value === "" ? null : Number(rent.value) });
  count.textContent = hits.length + (hits.length === 1 ? " match" : " matches");
  list.replaceChildren(...hits.map(card));
  if (!hits.length) {
    list.append(element("p", "No listings match this search. Try a different keyword or widen the filters.", "empty"));
  }
}

function submitSearch() {
  q.value = q.value.trim();
  if (!form.reportValidity()) return;
  const url = new URL(location.href);
  url.search = "";
  for (const field of [q, city, beds, rent]) {
    if (field.value !== "") url.searchParams.set(field.name, field.value);
  }
  if (allWords.checked) url.searchParams.set("all", "1");
  if (url.href !== location.href) history.pushState(null, "", url);
  showResults();
}

async function start() {
  const response = await fetch("./index-data.json");
  if (!response.ok) throw new Error("Catalogue unavailable");
  index = await response.json();
  const cities = [...new Set(index.listings.map(row => row.city))].sort();
  const sizes = [...new Set(index.listings.map(row => row.bedrooms))].sort((a, b) => a - b);
  for (const name of cities) city.add(new Option(name, name));
  for (const size of sizes) beds.add(new Option(String(size), String(size)));
  readLocation();
  showResults();
  form.querySelector(".submit").disabled = false;
  form.addEventListener("submit", event => { event.preventDefault(); submitSearch(); });
  for (const button of form.querySelectorAll("[data-example]")) {
    button.addEventListener("click", () => {
      q.value = button.dataset.example;
      submitSearch();
    });
  }
  window.addEventListener("popstate", () => { readLocation(); showResults(); });
}

start().catch(() => {
  count.textContent = "Catalogue unavailable";
  list.replaceChildren(element("p", "The catalogue could not load. Refresh the page to try again.", "empty"));
});
