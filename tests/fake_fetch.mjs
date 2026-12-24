// Loaded before a Node example: sends its calls to the fake API, without its waits.
const real = globalThis.fetch;
globalThis.fetch = (url, options) => real(url.replace("https://api.crawlbench.com", process.env.FAKE_API), options);
const wait = globalThis.setTimeout;
globalThis.setTimeout = (done, ms, ...rest) => wait(done, ms > 5_000 ? ms : 0, ...rest);
