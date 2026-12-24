"""Runs every example as a reader would, in Python and Node, against a small fake of the API."""

import csv
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).parent.parent
LINK = "https://www.facebook.com/marketplace/item/1"
PYTHON = """
import runpy, sys, time
sys.path.insert(0, sys.argv[1] + "/python")
import crawlbench
crawlbench.API = sys.argv[2] + "/v1/marketplace"
time.sleep = lambda seconds: None
sys.argv = sys.argv[3:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def listing(number, title):
    return {
        "id": str(number),
        "url": f"https://www.facebook.com/marketplace/item/{number}",
        "title": title,
        "price": {"amount": 1450.0, "currency": "USD", "was": None},
        "posted_at": "2026-12-24T10:00:00Z",
        "place": {"name": "Austin, Texas", "distance_km": 3.0},
        "photos": ["https://example.com/1.jpg", "https://example.com/2.jpg"],
    }


class FakeApi(BaseHTTPRequestHandler):
    calls = []
    refusals = []

    def do_GET(self):
        self.answer(None)

    def do_POST(self):
        self.answer(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))

    def answer(self, body):
        url = urlparse(self.path)
        path = unquote(url.path).removeprefix("/v1/marketplace")
        params = {name: values[0] for name, values in parse_qs(url.query).items()}
        self.calls.append((self.command, path, body or params, self.headers["Authorization"]))
        if body and not self.headers["Idempotency-Key"]:
            return self.send(400, {"error": {"code": "x", "message": "Send an Idempotency-Key header."}})
        if self.refusals:
            status, message = self.refusals.pop(0)
            if message is None:
                return self.send(status, "<html>Bad gateway</html>")
            return self.send(status, {"error": {"code": "x", "message": message}})
        if path == "/search":
            bare = {"price": {"amount": None, "currency": None, "was": None}, "place": {"name": None, "distance_km": None}}
            rows = [listing(1, "Herman Miller Aeron"), listing(2, '=HYPERLINK("x")') | bare]
            return self.send(200, {"data": rows, "meta": {"credits": 1}})
        if path == "/items":
            rows = [{**listing(1, "Aeron"), "outcome": "ok"}, {"id": "2", "outcome": "not_found"}]
            return self.send(200, {"data": rows, "meta": {"credits": 2}})
        if path == "/status":
            rows = [{"id": "1", "status": "sold", "outcome": "ok"}, {"id": "2", "status": None, "outcome": "unavailable"}, {"id": "3", "status": None, "outcome": "no_credits"}]
            return self.send(200, {"data": rows, "meta": {"credits": 1}})
        usual = {"amount": 1600.0, "low": 1400.0, "high": 1900.0, "currency": "USD", "similar_listings": 24}
        priced = "2" not in path
        self.send(200, {"data": listing(1, "Aeron") | {
            "usual_price": usual if priced else None, "usual_price_status": "priced" if priced else "few_similar",
        }})

    def send(self, status, body):
        self.send_response(status)
        self.send_header("Retry-After", "1")
        self.end_headers()
        self.wfile.write((body if isinstance(body, str) else json.dumps(body)).encode())

    def log_message(self, *_):
        pass


class ExamplesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), FakeApi)
        cls.address = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)

    def setUp(self):
        FakeApi.calls.clear()
        FakeApi.refusals.clear()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def run_both(self, name, *args, key="cb_live_x"):
        """Runs one example in both languages. Yields what each printed."""
        fake = (ROOT / "tests/fake_fetch.mjs").as_uri()
        commands = {
            "python": [sys.executable, "-c", PYTHON, ROOT, self.address, ROOT / f"python/{name}.py", *args],
            "node": ["node", "--import", fake, ROOT / f"node/{name.replace('_', '-')}.mjs", *args],
        }
        environment = {name: value for name, value in os.environ.items() if name != "CB_KEY"} | {"FAKE_API": self.address}
        if key:
            environment["CB_KEY"] = key
        for language, command in commands.items():
            with self.subTest(language):
                yield subprocess.run(command, cwd=self.folder, env=environment, capture_output=True, text=True, timeout=30)

    def test_search_to_csv(self):
        for run in self.run_both("search_to_csv", "Austin, Texas", "herman miller aeron"):
            self.assertEqual(run.stdout, "2 listings saved to listings.csv. Credits used: 1\n", run.stderr)
            rows = list(csv.DictReader((self.folder / "listings.csv").read_text(encoding="utf-8-sig").splitlines()))
            self.assertEqual([row["title"] for row in rows], ["Herman Miller Aeron", "'=HYPERLINK(\"x\")"])
            self.assertEqual((rows[0]["town"], float(rows[0]["price"])), ("Austin, Texas", 1450))
            self.assertEqual((rows[1]["town"], rows[1]["price"]), ("", ""))
            (self.folder / "listings.csv").unlink()
        wanted = {"place": "Austin, Texas", "query": "herman miller aeron", "match": "words", "newest": "true", "max_pages": "1"}
        self.assertEqual(FakeApi.calls, [("GET", "/search", wanted, "Bearer cb_live_x")] * 2)

    def test_read_listings(self):
        for run in self.run_both("read_listings", LINK, "2"):
            self.assertEqual(
                run.stdout, "Aeron, 1,450 USD, 2 photos\n2: Facebook has no such listing.\nSaved to listings.json. Credits used: 2\n", run.stderr
            )
            self.assertEqual(len(json.loads((self.folder / "listings.json").read_text(encoding="utf-8"))), 2)
            (self.folder / "listings.json").unlink()
        self.assertEqual(FakeApi.calls, [("POST", "/items", {"ids": [LINK, "2"]}, "Bearer cb_live_x")] * 2)

    def test_check_sold(self):
        for run in self.run_both("check_sold", LINK, "2"):
            self.assertEqual(
                run.stdout,
                "1: sold\n2: Facebook did not answer. It cost nothing, run it again.\n"
                "3: Not read, you have no credits left. Add some: https://crawlbench.com/pricing#marketplace-api\nCredits used: 1\n",
                run.stderr,
            )

    def test_usual_price(self):
        for run in self.run_both("usual_price", LINK):
            self.assertEqual(
                run.stdout, "Aeron: 1,450 USD\nSimilar listings usually ask 1,600 USD (24 compared).\n", run.stderr
            )
        self.assertEqual(FakeApi.calls, [("GET", f"/items/{LINK}", {"usual_price": "true"}, "Bearer cb_live_x")] * 2)
        for run in self.run_both("usual_price", "2"):
            self.assertIn("There are too few similar listings for a usual price.", run.stdout)

    def test_every_example_says_what_went_wrong_and_what_to_do(self):
        examples = {"search_to_csv": ("Austin", "desk"), "read_listings": (LINK,), "check_sold": (LINK,), "usual_price": (LINK,)}
        problems = [
            ([(401, "")], "Crawlbench refused the key in CB_KEY. Copy it again from your account."),
            ([(402, "")], "You have no credits left. Add some: https://crawlbench.com/pricing#marketplace-api"),
            ([(503, "Facebook could not be read just now.")] * 3, "Facebook could not be read just now."),
            ([(422, "place matches several places.")], "place matches several places."),
            ([(502, None)], "Crawlbench did not answer. Run it again in a minute."),
        ]
        for name, args in examples.items():
            for refusals, words in problems:
                FakeApi.refusals[:] = refusals
                for run in self.run_both(name, *args):
                    self.assertEqual((run.returncode, run.stdout, run.stderr), (1, "", words + "\n"))
                    FakeApi.refusals[:] = refusals
                FakeApi.refusals.clear()
            for run in self.run_both(name, *args, key=None):
                self.assertIn("CB_KEY is not set. Get a key", run.stderr)

    def test_a_key_with_a_stray_character_is_never_printed(self):
        for run in self.run_both("check_sold", LINK, key="cb_live_\nSECRET"):
            self.assertEqual(run.stderr, "CB_KEY has a character that is not part of a key. Copy the key again.\n")
        for run in self.run_both("check_sold", LINK, key="cb_live_x-1\r\n"):
            self.assertIn("1: sold", run.stdout)

    def test_it_tries_again_when_facebook_did_not_answer(self):
        FakeApi.refusals[:] = [(503, "busy")]
        for run in self.run_both("check_sold", LINK):
            self.assertIn("1: sold", run.stdout)
            FakeApi.refusals[:] = [(503, "busy")]

    def run_sheet(self, key="cb_live_x"):
        environment = os.environ | {"FAKE_API": self.address, "CB_KEY": key}
        return subprocess.run(["node", ROOT / "tests/fake_sheet.mjs"], env=environment, capture_output=True, text=True, timeout=30)

    def test_the_google_sheet_adds_each_listing_once(self):
        rows = json.loads(self.run_sheet().stdout)
        self.assertEqual([row[:4] for row in rows], [
            ["id", "title", "price", "currency"],
            ["1", "Herman Miller Aeron", 1450, "USD"],
            ["2", "'=HYPERLINK(\"x\")", None, None],
        ])
        wanted = {"place": "Austin, Texas", "query": "herman miller aeron", "match": "words", "newest": "true", "max_pages": "1"}
        self.assertEqual(FakeApi.calls, [("GET", "/search", wanted, "Bearer cb_live_x")] * 2)

    def test_the_google_sheet_says_what_went_wrong(self):
        for status, words in ((401, "refused the key"), (402, "no credits left"), (422, "busy"), (503, "did not answer"), (502, "did not answer")):
            FakeApi.refusals[:] = [(status, "busy")]
            self.assertIn(words, self.run_sheet().stderr)
        self.assertIn("Add a script property CB_KEY", self.run_sheet(key="").stderr)


class N8nTest(unittest.TestCase):
    def test_the_workflow_is_the_five_nodes_with_no_key_inside(self):
        text = (ROOT / "n8n/new-listings.json").read_text()
        workflow = json.loads(text)
        nodes = workflow["nodes"]
        self.assertEqual(
            [node["type"].split(".")[1] for node in nodes],
            ["scheduleTrigger", "httpRequest", "splitOut", "removeDuplicates", "noOp"],
        )
        self.assertEqual(nodes[1]["parameters"]["url"], "https://api.crawlbench.com/v1/marketplace/search")
        names = [node["name"] for node in nodes]
        joined = {name: outputs["main"][0][0]["node"] for name, outputs in workflow["connections"].items()}
        self.assertEqual(joined, dict(zip(names, names[1:])))
        self.assertEqual(nodes[3]["parameters"]["dedupeValue"], "={{ $json.id }}")
        self.assertNotIn("credentials", text)
        self.assertNotIn("cb_live", text)


if __name__ == "__main__":
    unittest.main()
