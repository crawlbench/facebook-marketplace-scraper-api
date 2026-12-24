// Calls the Marketplace API with your key, and says in plain words what went wrong.

const API = "https://api.crawlbench.com/v1/marketplace";
const ADD_CREDITS = "Add some: https://crawlbench.com/pricing#marketplace-api";

// What an answer for many listings says about one it could not read.
export const NOT_READ = {
  unavailable: "Facebook did not answer. It cost nothing, run it again.",
  not_found: "Facebook has no such listing.",
  no_credits: `Not read, you have no credits left. ${ADD_CREDITS}`,
};

// Returns the JSON answer. Sends a GET, or a POST when there is a body.
export async function call(path, { params = {}, body } = {}) {
  const key = (process.env.CB_KEY ?? "").trim();
  if (!key) stop("CB_KEY is not set. Get a key with 100 free credits: https://crawlbench.com/marketplace-api/signup");
  if (!/^[\w-]+$/.test(key)) stop("CB_KEY has a character that is not part of a key. Copy the key again.");

  const headers = { Authorization: `Bearer ${key}`, "User-Agent": "crawlbench-examples-node" };
  if (body) {
    // The API takes each Idempotency-Key once, so a repeated send is never charged twice.
    Object.assign(headers, { "Content-Type": "application/json", "Idempotency-Key": crypto.randomUUID() });
  }

  for (let triesLeft = 2; ; triesLeft--) {
    let answer, data;
    try {
      answer = await fetch(`${API}${path}?${new URLSearchParams(params)}`, {
        method: body ? "POST" : "GET",
        headers,
        body: body && JSON.stringify(body),
        signal: AbortSignal.timeout(60_000),
      });
      data = await answer.json();
    } catch {
      stop("Crawlbench did not answer. Run it again in a minute.");
    }

    if (answer.ok) return data;
    if (answer.status === 401) stop("Crawlbench refused the key in CB_KEY. Copy it again from your account.");
    if (answer.status === 402) stop(`You have no credits left. ${ADD_CREDITS}`);
    if (![429, 503].includes(answer.status) || !triesLeft) stop(data.error.message);
    await new Promise((done) => setTimeout(done, 1000 * (answer.headers.get("Retry-After") ?? 5)));
  }
}

export function price({ amount, currency }) {
  if (!amount) return "no price";
  const digits = { minimumFractionDigits: 2, maximumFractionDigits: 2 };
  return `${amount.toLocaleString("en-US", digits).replace(".00", "")} ${currency ?? ""}`.trim();
}

export function stop(message) {
  console.error(message);
  process.exit(1);
}
