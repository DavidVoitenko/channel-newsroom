import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path

from channel_newsroom.panel import MAX_BODY_BYTES, make_server
from channel_newsroom.store import Store


class PanelTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.database = Path(temporary.name) / "drafts.sqlite3"
        self.server = make_server(self.database)
        self.port = self.server.server_port
        self.origin = f"http://127.0.0.1:{self.port}"
        worker = threading.Thread(
            target=self.server.serve_forever, kwargs={"poll_interval": 0.02}
        )
        worker.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(worker.join)
        self.addCleanup(self.server.shutdown)

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        try:
            connection.request(method, path, body, headers or {})
            response = connection.getresponse()
            return response.status, response.headers, response.read()
        finally:
            connection.close()

    def post(self, path, token, body):
        code, _, data = self.request(
            "POST", path, json.dumps(body), self.headers(token)
        )
        return code, json.loads(data)

    def headers(self, token):
        return {
            "Origin": self.origin,
            "X-CSRF-Token": token,
            "Content-Type": "application/json",
        }

    def queue(self):
        code, _, data = self.request("GET", "/api/drafts")
        self.assertEqual(code, 200)
        return json.loads(data)

    def test_create_edit_approve_and_return_through_http(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        initial = self.queue()
        self.assertEqual(initial["drafts"], [])
        token = initial["token"]
        draft = {
            "title": "Редакційна чернетка",
            "source_url": "https://example.com/source",
            "body": "Original text\nSecond line",
        }
        code, result = self.post("/api/drafts", token, draft)
        self.assertEqual(code, 201)
        draft_id = result["draft"]["id"]
        self.assertEqual(result["draft"]["status"], "draft")
        self.assertEqual(
            self.post("/api/drafts", token, draft)[1]["draft"]["id"], draft_id
        )
        path = f"/api/drafts/{draft_id}/review"
        revised = "Оновлений текст <script>throw 1</script>"
        code, result = self.post(path, token, {"action": "approve", "body": revised})
        self.assertEqual(code, 200)
        self.assertEqual(result["draft"]["status"], "approved")
        self.assertEqual(result["draft"]["body"], revised)
        self.assertEqual(self.post(path, token, {"action": "approve"})[0], 400)
        code, result = self.post(path, token, {"action": "return"})
        self.assertEqual(code, 200)
        self.assertEqual(result["draft"]["status"], "returned")
        self.assertEqual(self.queue()["drafts"], [result["draft"]])
        with Store(self.database) as store:
            self.assertEqual(store.get(draft_id)["body"], revised)

    def test_static_assets_have_an_isolated_same_origin_policy(self):
        code, headers, body = self.request("GET", "/?lang=uk")
        self.assertEqual(code, 200)
        self.assertIn(b'<script src="/panel.js" defer></script>', body)
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(headers["Cross-Origin-Resource-Policy"], "same-origin")
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertIn("default-src 'none'", headers["Content-Security-Policy"])
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
        code, headers, body = self.request("GET", "/panel.js")
        self.assertEqual(code, 200)
        self.assertEqual(headers.get_content_type(), "text/javascript")
        self.assertNotIn(b"innerHTML", body)
        self.assertEqual(self.request("GET", "/static/../panel.py")[0], 404)

    def test_host_origin_and_token_are_required(self):
        code, _, body = self.request(
            "GET", "/api/drafts", headers={"Host": "example.com"}
        )
        self.assertEqual(code, 403)
        self.assertNotIn(b'"token"', body)
        token = self.queue()["token"]
        for key, value in (
            ("Host", "example.com"),
            ("Origin", "http://example.com"),
            ("Origin", "null"),
            ("Origin", None),
            ("X-CSRF-Token", "invalid"),
            ("X-CSRF-Token", None),
        ):
            with self.subTest(key=key, value=value):
                headers = self.headers(token)
                if value is None:
                    del headers[key]
                else:
                    headers[key] = value
                code, response_headers, _ = self.request(
                    "POST", "/api/drafts", "{}", headers
                )
                self.assertEqual(code, 403)
                self.assertIsNone(response_headers.get("Access-Control-Allow-Origin"))
        self.assertEqual(self.queue()["drafts"], [])

    def test_rejects_bad_json_and_oversized_body(self):
        token = self.queue()["token"]
        headers = self.headers(token)
        self.assertEqual(self.request("POST", "/api/drafts", "{", headers)[0], 400)
        self.assertEqual(self.request("POST", "/api/drafts", "[]", headers)[0], 400)
        self.assertEqual(
            self.request("POST", "/api/drafts", " " * (MAX_BODY_BYTES + 1), headers)[0],
            413,
        )
        self.assertEqual(
            self.post("/api/drafts/123/review", token, {"action": "approve"})[0], 404
        )
        self.assertEqual(
            self.post("/api/drafts/123/review", token, {"action": "send"})[0], 400
        )
        headers["Content-Type"] = "text/plain"
        self.assertEqual(self.request("POST", "/api/drafts", "{}", headers)[0], 415)
        self.assertEqual(self.queue()["drafts"], [])
