"""Compares a listing's price with what similar listings ask. Costs 2 credits, or 1 when there is no usual price.

python3 python/usual_price.py LINK
"""

import sys
import urllib.parse

from crawlbench import call, price

NO_PRICE = {
    "not_priced_yet": "We could not work out a usual price now.",
    "few_similar": "There are too few similar listings for a usual price.",
    "no_category": "We do not know what kind of item this is.",
    "no_credits": "You have no credits left for the usual price.",
}

if len(sys.argv) != 2:
    sys.exit(__doc__)

item = call(f"/items/{urllib.parse.quote(sys.argv[1], safe='')}", {"usual_price": "true"})["data"]
usual = item["usual_price"]

print(f"{item['title']}: {price(item['price'])}")
if usual:
    print(f"Similar listings usually ask {price(usual)} ({usual['similar_listings']} compared).")
else:
    print(NO_PRICE[item["usual_price_status"]])
