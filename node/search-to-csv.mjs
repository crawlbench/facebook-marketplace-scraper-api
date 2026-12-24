// Saves the newest listings for a place and words to listings.csv. Costs 1 credit.
//
// node node/search-to-csv.mjs "Austin, Texas" "herman miller aeron"

import { writeFileSync } from "node:fs";
import { call, stop } from "./crawlbench.mjs";

const [place, query] = process.argv.slice(2);
if (!place || !query) stop('node node/search-to-csv.mjs "Austin, Texas" "herman miller aeron"');

const { data, meta } = await call("/search", {
  params: { place, query, match: "words", newest: true, max_pages: 1 },
});

// A title that starts with = + - or @ would run as a formula in a spreadsheet.
const safe = (text) => (/^[=+\-@\t\r]/.test(text) ? `'${text}` : text);
const cell = (value) => `"${String(value ?? "").replaceAll('"', '""')}"`;

const rows = data.map((item) => [
  item.id, safe(item.title), item.price.amount, item.price.currency, safe(item.place.name), item.posted_at, item.url,
]);
const header = ["id", "title", "price", "currency", "town", "posted_at", "url"];
// Excel reads the first character as a sign that the file is UTF-8.
writeFileSync("listings.csv", "\ufeff" + [header, ...rows].map((row) => row.map(cell).join(",") + "\n").join(""));

console.log(`${data.length} listings saved to listings.csv. Credits used: ${meta.credits}`);
