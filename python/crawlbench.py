"""Calls the Marketplace API with your key, and says in plain words what went wrong."""

import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

API = "https://api.crawlbench.com/v1/marketplace"
ADD_CREDITS = "Add some: https://crawlbench.com/pricing#marketplace-api"

# What an answer for many listings says about one it could not read.
NOT_READ = {
    "unavailable": "Facebook did not answer. It cost nothing, run it again.",
    "not_found": "Facebook has no such listing.",
    "no_credits": f"Not read, you have no credits left. {ADD_CREDITS}",
}


def call(path, params=None, body=None):
    """Returns the JSON answer. Sends a GET, or a POST when there is a body."""
    key = os.environ.get("CB_KEY", "").strip()
    if not key:
        sys.exit("CB_KEY is not set. Get a key with 100 free credits: https://crawlbench.com/marketplace-api/signup")
    if not re.fullmatch(r"[\w-]+", key, re.ASCII):
        sys.exit("CB_KEY has a character that is not part of a key. Copy the key again.")

    url = f"{API}{path}?{urllib.parse.urlencode(params or {})}"
    headers = {"Authorization": f"Bearer {key}", "User-Agent": "crawlbench-examples-python"}
    if body:
        # The API takes each Idempotency-Key once, so a repeated send is never charged twice.
        headers |= {"Content-Type": "application/json", "Idempotency-Key": str(uuid.uuid4())}
    request = urllib.request.Request(url, json.dumps(body).encode() if body else None, headers)
    for tries_left in (2, 1, 0):
        try:
            try:
                answer = urllib.request.urlopen(request, timeout=60)
            except urllib.error.HTTPError as error:
                answer = error  # A refusal is an answer too.
            data = json.load(answer)
        except (OSError, http.client.HTTPException, ValueError):
            sys.exit("Crawlbench did not answer. Run it again in a minute.")

        if answer.status == 200:
            return data
        if answer.status == 401:
            sys.exit("Crawlbench refused the key in CB_KEY. Copy it again from your account.")
        if answer.status == 402:
            sys.exit(f"You have no credits left. {ADD_CREDITS}")
        if answer.status not in (429, 503) or not tries_left:
            sys.exit(data["error"]["message"])
        time.sleep(int(answer.headers.get("Retry-After", 5)))


def price(money):
    if not money["amount"]:
        return "no price"
    amount = f"{money['amount']:,.2f}".replace(".00", "")
    return f"{amount} {money['currency'] or ''}".strip()
