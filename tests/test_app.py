"""Runs the app headless with Streamlit's AppTest: against a local stub of the API's reply shapes
(null answer, null titles and dates, empty cells, a page the site refused), then live on the no key lists.

    pip install -r requirements.txt && python -m unittest discover tests
"""

import json
import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "streamlit_app.py")


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/v1/data/lists/search"):
            return self.send(200, {"lists": [{"page": "/data/stub", "title": None, "rows": 2, "price_usd": 15.0}]})
        if self.path.startswith("/v1/data/lists/sample"):
            return self.send(200, {"title": "Stub list", "total_rows": 2, "price_cents": 1500, "columns": ["Company", "ZIP", "Source"],
                                   "rows": [{"Company": "Acme", "ZIP": "02139", "Source": "https://example.org/a"}, {"Company": None, "ZIP": None, "Source": None}]})
        if self.headers.get("Authorization") != "Bearer test_key":
            return self.send(402, {"error": "PAYMENT-SIGNATURE header is required"})
        self.send(200, {"data": {"answer": None, "sources": [{"url": "https://example.org/a", "title": None, "snippet": "s", "published": None}]}})

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self.send(200, {"data": {"results": [{"url": "https://example.org/x", "status": "blocked", "reason": "the site refused", "title": None, "text": ""}]}})


class AppTestCase(unittest.TestCase):
    def test_stub(self):
        server = HTTPServer(("127.0.0.1", 0), Stub)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        os.environ["SPECSTREAM_API_BASE"] = f"http://127.0.0.1:{server.server_port}"
        os.environ.pop("SPECSTREAM_API_KEY", None)
        at = AppTest.from_file(APP, default_timeout=60).run()
        self.assertFalse(at.exception)
        frame = at.dataframe[0].value
        self.assertEqual(list(frame["ZIP"].fillna("")), ["02139", ""])
        self.assertEqual(at.metric[0].value, "2")

        at.button(key="search_go").click().run()
        self.assertIn("Add your SpecStream API key", at.error[0].value)

        at.text_input(key="api_key").set_value("test_key").run()
        at.button(key="search_go").click().run()
        self.assertFalse(at.error)
        self.assertIn("https://example.org/a", at.markdown[-1].value + "".join(m.value for m in at.markdown))

        at.button(key="read_go").click().run()
        self.assertIn("the site refused", at.warning[0].value)
        server.shutdown()

    def test_server_key_stays_on_the_server(self):
        server = HTTPServer(("127.0.0.1", 0), Stub)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        os.environ["SPECSTREAM_API_BASE"] = f"http://127.0.0.1:{server.server_port}"
        os.environ["SPECSTREAM_API_KEY"] = "test_key"
        try:
            at = AppTest.from_file(APP, default_timeout=60).run()
            self.assertEqual(at.text_input(key="api_key").value, "")
            at.button(key="search_go").click().run()
            self.assertFalse(at.error, [e.value for e in at.error])
        finally:
            os.environ.pop("SPECSTREAM_API_KEY", None)
            server.shutdown()

    def test_live_lists_no_key(self):
        os.environ["SPECSTREAM_API_BASE"] = "https://api.specstream.ai"
        at = AppTest.from_file(APP, default_timeout=60)
        at.session_state["words"] = "crowdfunding safe"
        at.run()
        self.assertFalse(at.exception)
        self.assertFalse(at.error, [e.value for e in at.error])
        frame = at.dataframe[0].value
        self.assertEqual(len(frame), 10)
        self.assertTrue(all(len(cik) == 10 for cik in frame["SEC CIK"]))
        print(f"\nlive: {at.subheader[0].value}, {at.metric[0].value} rows")


if __name__ == "__main__":
    unittest.main()
