"""Runs the search example with the key in CB_KEY. Fails when its file no longer holds listings. Costs 1 credit."""

import csv
import subprocess
import sys
from pathlib import Path

EXAMPLE = Path(__file__).parent.parent / "python/search_to_csv.py"

subprocess.run([sys.executable, EXAMPLE, "Austin, Texas", "chair"], check=True)
with open("listings.csv", encoding="utf-8-sig") as file:
    rows = list(csv.DictReader(file))
if not rows:
    sys.exit("No chair for sale near Austin: the search is broken.")
for row in rows:
    assert row["id"].isdigit() and row["title"] and row["url"].endswith(row["id"]), row
