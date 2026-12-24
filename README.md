# Facebook Marketplace scraper API: examples

Short Python and Node examples that search Facebook Marketplace, read listings, check what sold and compare prices, plus a Google Sheet and an n8n workflow. For developers. No Facebook login, no browser, no proxies.

![The search example saves nine listings to a CSV file for one credit](docs/terminal.png)

## Which one do I need?

| You want | Use |
| --- | --- |
| Alerts from your own code, in Telegram, Discord or Slack | [facebook-marketplace-alert-bot](https://github.com/crawlbench/facebook-marketplace-alert-bot) |
| Marketplace inside Claude, ChatGPT or Cursor | [facebook-marketplace-mcp](https://github.com/crawlbench/facebook-marketplace-mcp) |
| Listings in your own app, a sheet or n8n | [facebook-marketplace-scraper-api](https://github.com/crawlbench/facebook-marketplace-scraper-api) |
| Alerts with a price check, an assistant and a team, and nothing to run | [Crawlbench Deals](https://crawlbench.com/signup?utm_source=github&utm_campaign=facebook-marketplace-scraper-api) |

## Start in three steps

You need Python 3.9 or later, or Node 20 or later. No packages to install.

1. [Sign up](https://crawlbench.com/marketplace-api/signup?utm_source=github&utm_campaign=facebook-marketplace-scraper-api) and copy your key. You get 100 free credits, no card.

2. Get the examples and set your key.

   ```bash
   git clone https://github.com/crawlbench/facebook-marketplace-scraper-api.git
   cd facebook-marketplace-scraper-api
   export CB_KEY="paste your key here"
   ```

3. Search a place. The listings land in `listings.csv`.

   ```bash
   python3 python/search_to_csv.py "Austin, Texas" "herman miller aeron"
   ```

   In Node: `node node/search-to-csv.mjs "Austin, Texas" "herman miller aeron"`

On Windows, set the key with `$env:CB_KEY="paste your key here"` in PowerShell, and write `python` where it says `python3`.

## The examples

`LINK` is a listing's link, like the ones in the `url` column of `listings.csv`.

| Job | Python | Node | Credits |
| --- | --- | --- | --- |
| Save the newest listings for a place and words to a CSV | `python/search_to_csv.py PLACE WORDS` | `node/search-to-csv.mjs PLACE WORDS` | 1, for up to 96 listings |
| Read full descriptions and photos of up to 50 listings | `python/read_listings.py LINK LINK` | `node/read-listings.mjs LINK LINK` | 1 for each link |
| Check which of up to 100 listings sold | `python/check_sold.py LINK LINK` | `node/check-sold.mjs LINK LINK` | 1 for each link |
| Compare a listing with its usual price | `python/usual_price.py LINK` | `node/usual-price.mjs LINK` | 2, or 1 when it has no usual price |

**Google Sheet:** [google-sheets/new-listings.gs](google-sheets/new-listings.gs) adds new listings to a sheet, each one once. 1 credit a run.

1. In your sheet open Extensions, then Apps Script. Replace the code there with the file, and save.
2. In Project Settings add a script property `CB_KEY` with your key.
3. In the Editor run `addNewListings`. Google asks you to allow it the first time.
4. To run it every hour, open Triggers and add one for `addNewListings`: time-driven, hour timer.

**n8n:** [n8n/new-listings.json](n8n/new-listings.json) passes on each new listing, every hour. 1 credit a run.

1. In n8n import the file.
2. Open the Search Marketplace node, make a Bearer Auth credential and paste your key.
3. Run it once. The first run passes on every listing that is up.
4. Replace the last node with Slack, Google Sheets or any other, then publish the workflow.

[How it works](https://crawlbench.com/blog/facebook-marketplace-n8n-workflow?utm_source=github&utm_campaign=facebook-marketplace-scraper-api).

## What it costs

A page of listings is 1 credit, each listing read or checked is 1, and a usual price is 1 more. A call Facebook does not answer is free.

Example: search once, read 10 listings, and check the same 10 a week later: 1 + 10 + 10 = 21 credits. The $39 a month plan has 25,000 credits. [See all plans](https://crawlbench.com/pricing?utm_source=github&utm_campaign=facebook-marketplace-scraper-api#marketplace-api).

## Settings

- **Your search:** place, words, category, price, condition, radius and more are in the [API docs](https://crawlbench.com/developers/marketplace-api?utm_source=github&utm_campaign=facebook-marketplace-scraper-api). Add them where `search_to_csv` calls `/search`.
- **Your key:** the examples read it from `CB_KEY`. Keep it out of your code.

## Common errors

| It says | What to do |
| --- | --- |
| You have no credits left | [Add credits](https://crawlbench.com/pricing?utm_source=github&utm_campaign=facebook-marketplace-scraper-api#marketplace-api). |
| Crawlbench refused the key in CB_KEY | Copy the key again from your account and set `CB_KEY`. |
| Facebook could not be read just now | Run it again in 30 seconds. It cost nothing. |
| place matches several places | Use one of the names it lists. |

## Help

Open an issue here, or [write to us](https://crawlbench.com/contact?utm_source=github&utm_campaign=facebook-marketplace-scraper-api).

Not affiliated with Meta or Facebook. [MIT licence](LICENSE).
