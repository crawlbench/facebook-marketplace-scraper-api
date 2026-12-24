// Compares a listing's price with what similar listings ask. Costs 2 credits, or 1 when there is no usual price.
//
// node node/usual-price.mjs LINK

import { call, price, stop } from "./crawlbench.mjs";

const NO_PRICE = {
  not_priced_yet: "We could not work out a usual price now.",
  few_similar: "There are too few similar listings for a usual price.",
  no_category: "We do not know what kind of item this is.",
  no_credits: "You have no credits left for the usual price.",
};

const [link] = process.argv.slice(2);
if (!link) stop("node node/usual-price.mjs LINK");

const { data: item } = await call(`/items/${encodeURIComponent(link)}`, { params: { usual_price: true } });
const usual = item.usual_price;

console.log(`${item.title}: ${price(item.price)}`);
console.log(
  usual
    ? `Similar listings usually ask ${price(usual)} (${usual.similar_listings} compared).`
    : NO_PRICE[item.usual_price_status],
);
