// Says if each of up to 100 listings is available, pending, sold or gone. Costs 1 credit each.
//
// node node/check-sold.mjs LINK [LINK ...]

import { NOT_READ, call, stop } from "./crawlbench.mjs";

const ids = process.argv.slice(2);
if (!ids.length) stop("node node/check-sold.mjs LINK [LINK ...]");

const { data, meta } = await call("/status", { body: { ids } });

for (const item of data) console.log(`${item.id}: ${item.status ?? NOT_READ[item.outcome]}`);
console.log(`Credits used: ${meta.credits}`);
