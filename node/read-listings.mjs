// Saves the full description, photos and details of up to 50 listings to listings.json. Costs 1 credit each.
//
// node node/read-listings.mjs LINK [LINK ...]

import { writeFileSync } from "node:fs";
import { NOT_READ, call, price, stop } from "./crawlbench.mjs";

const ids = process.argv.slice(2);
if (!ids.length) stop("node node/read-listings.mjs LINK [LINK ...]");

const { data, meta } = await call("/items", { body: { ids } });
writeFileSync("listings.json", JSON.stringify(data, null, 2));

for (const item of data) {
  console.log(
    item.outcome === "ok"
      ? `${item.title}, ${price(item.price)}, ${item.photos.length} photos`
      : `${item.id}: ${NOT_READ[item.outcome]}`,
  );
}

console.log(`Saved to listings.json. Credits used: ${meta.credits}`);
