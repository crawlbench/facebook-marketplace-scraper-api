"""Saves the full description, photos and details of up to 50 listings to listings.json. Costs 1 credit each.

python3 python/read_listings.py LINK [LINK ...]
"""

import json
import sys

from crawlbench import NOT_READ, call, price

if len(sys.argv) < 2:
    sys.exit(__doc__)

answer = call("/items", body={"ids": sys.argv[1:]})

with open("listings.json", "w", encoding="utf-8") as file:
    json.dump(answer["data"], file, indent=2, ensure_ascii=False)

for item in answer["data"]:
    if item["outcome"] == "ok":
        print(f"{item['title']}, {price(item['price'])}, {len(item['photos'])} photos")
    else:
        print(f"{item['id']}: {NOT_READ[item['outcome']]}")

print(f"Saved to listings.json. Credits used: {answer['meta']['credits']}")
