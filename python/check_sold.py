"""Says if each of up to 100 listings is available, pending, sold or gone. Costs 1 credit each.

python3 python/check_sold.py LINK [LINK ...]
"""

import sys

from crawlbench import NOT_READ, call

if len(sys.argv) < 2:
    sys.exit(__doc__)

answer = call("/status", body={"ids": sys.argv[1:]})

for item in answer["data"]:
    print(f"{item['id']}: {item['status'] or NOT_READ[item['outcome']]}")

print(f"Credits used: {answer['meta']['credits']}")
