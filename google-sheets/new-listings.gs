// Adds new Facebook Marketplace listings to a "Listings" tab. Each run costs 1 credit for each search.
//
// Setup: README.md, under Google Sheet.

const SEARCHES = [
  { place: "Austin, Texas", query: "herman miller aeron", match: "words", newest: true, max_pages: 1 },
];

const HEADER = ["id", "title", "price", "currency", "town", "posted_at", "url"];

function addNewListings() {
  const book = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = book.getSheetByName("Listings") || book.insertSheet("Listings");
  if (sheet.getLastRow() === 0) {
    sheet.getRange("A:A").setNumberFormat("@"); // Ids are too long to be numbers in a sheet.
    sheet.appendRow(HEADER);
  }
  const seen = new Set(sheet.getRange(1, 1, sheet.getLastRow(), 1).getDisplayValues().flat());

  for (const search of SEARCHES) {
    const rows = readPage(search)
      .filter((item) => !seen.has(item.id))
      .map((item) => [
        item.id, safe(item.title), item.price.amount, item.price.currency, safe(item.place.name),
        item.posted_at ? new Date(item.posted_at) : "", item.url,
      ]);
    if (rows.length === 0) continue;
    sheet.getRange(sheet.getLastRow() + 1, 1, rows.length, HEADER.length).setValues(rows);
    rows.forEach((row) => seen.add(row[0]));
  }
}

function readPage(search) {
  const key = PropertiesService.getScriptProperties().getProperty("CB_KEY");
  if (!key) throw new Error("Add a script property CB_KEY with your key, in Project Settings.");

  const query = Object.entries(search).map((pair) => pair.map(encodeURIComponent).join("=")).join("&");
  const answer = UrlFetchApp.fetch(`https://api.crawlbench.com/v1/marketplace/search?${query}`, {
    headers: { Authorization: `Bearer ${key}` },
    muteHttpExceptions: true,
  });
  switch (answer.getResponseCode()) {
    case 200: return JSON.parse(answer.getContentText()).data;
    case 401: throw new Error("Crawlbench refused the key in CB_KEY. Copy it again from your account.");
    case 402: throw new Error("You have no credits left. Add some: https://crawlbench.com/pricing#marketplace-api");
    case 422: throw new Error(JSON.parse(answer.getContentText()).error.message);
    default: throw new Error("Facebook did not answer. It cost nothing, run it again in a minute.");
  }
}

// A title that starts with = + - or @ would run as a formula.
function safe(text) {
  return /^[=+\-@\t\r]/.test(text) ? `'${text}` : text;
}
