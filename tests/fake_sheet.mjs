// Runs google-sheets/new-listings.gs twice against a small fake of Google's services, and prints the sheet.
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const rows = [];
const sheet = {
  getLastRow: () => rows.length,
  appendRow: (row) => rows.push(row),
  getRange: (first, _column, count) => ({
    setNumberFormat: () => {},
    getDisplayValues: () => rows.slice(first - 1, first - 1 + count).map((row) => [String(row[0])]),
    setValues: (values) => rows.push(...values),
  }),
};
const services = {
  SpreadsheetApp: { getActiveSpreadsheet: () => ({ getSheetByName: () => sheet }) },
  PropertiesService: { getScriptProperties: () => ({ getProperty: (name) => process.env[name] }) },
  UrlFetchApp: {
    fetch: (url, { headers }) => {
      const target = url.replace("https://api.crawlbench.com", process.env.FAKE_API ?? "https://api.crawlbench.com");
      const args = ["-s", "--max-time", "60", "-w", "\n%{http_code}", "-H", `Authorization: ${headers.Authorization}`, target];
      const [, text, code] = execFileSync("curl", args, { encoding: "utf8" }).match(/^(.*)\n(\d+)$/s);
      return { getContentText: () => text, getResponseCode: () => Number(code) };
    },
  },
};
const script = readFileSync(new URL("../google-sheets/new-listings.gs", import.meta.url), "utf8");
try {
  vm.runInNewContext(`${script}\naddNewListings(); addNewListings();`, services);
  console.log(JSON.stringify(rows));
} catch (error) {
  console.error(error.message);
  process.exit(1);
}
