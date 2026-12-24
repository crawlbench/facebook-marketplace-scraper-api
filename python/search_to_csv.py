"""Saves the newest listings for a place and words to listings.csv. Costs 1 credit.

python3 python/search_to_csv.py "Austin, Texas" "herman miller aeron"
"""

import csv
import sys

from crawlbench import call


def safe(text):
    """A title that starts with = + - or @ would run as a formula in a spreadsheet."""
    return f"'{text}" if text and text[0] in "=+-@\t\r" else text


if len(sys.argv) != 3:
    sys.exit(__doc__)

place, words = sys.argv[1:]
answer = call("/search", {"place": place, "query": words, "match": "words", "newest": "true", "max_pages": 1})

with open("listings.csv", "w", newline="", encoding="utf-8-sig") as file:
    rows = csv.writer(file)
    rows.writerow(["id", "title", "price", "currency", "town", "posted_at", "url"])
    for item in answer["data"]:
        rows.writerow([
            item["id"], safe(item["title"]), item["price"]["amount"], item["price"]["currency"],
            safe(item["place"]["name"]), item["posted_at"], item["url"],
        ])

print(f"{len(answer['data'])} listings saved to listings.csv. Credits used: {answer['meta']['credits']}")
