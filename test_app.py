"""Run with: python -m unittest -v (needs the Playwright browser installed)."""
import asyncio
import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

os.environ["ALLOW_LOCAL"] = "1"
os.environ.pop("GEMINI_API_KEY", None)
import main

PAGES = {
    "/popup": "<button onclick=\"window.open('about:blank')\">Resume</button>",
    "/dead": "<button>Nothing</button>",
    "/blocked": "<h1>example.com</h1><p>Performing security verification</p>",
}


class Pages(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/demo":
            with open("demo.html", "rb") as f:
                body = f.read()
        else:
            body = PAGES.get(self.path, "").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class ScanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Pages)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def scan(self, path):
        run = dict(persona="confused", issues=[], log=[], mode="test",
                   status="running", action="", reason="")
        url = f"http://127.0.0.1:{self.server.server_port}{path}"
        asyncio.run(main.scan(run, url))
        return run, [issue["title"] for issue in run["issues"]]

    def test_demo_site_problems_are_found(self):
        run, titles = self.scan("/demo")
        self.assertEqual(run["status"], "done")
        self.assertIn("Script error after Do it", titles)
        self.assertIn("Unlabelled form field", titles)

    def test_new_tab_is_not_reported(self):
        self.assertEqual(self.scan("/popup")[1], [])

    def test_dead_button_is_reported(self):
        self.assertEqual(len(self.scan("/dead")[1]), 1)

    def test_blocked_site_stops_with_reason(self):
        run, titles = self.scan("/blocked")
        self.assertEqual(run["status"], "error")
        self.assertIn("blocked automated visitors", run["reason"])
        self.assertEqual(titles, [])


class UrlTests(unittest.TestCase):
    def test_only_web_addresses_are_accepted(self):
        for url in ("ftp://example.com", "file:///etc/passwd", "example.com"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                main.check(url)


if __name__ == "__main__":
    unittest.main()
