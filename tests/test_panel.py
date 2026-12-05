import http.client
import io
import json
import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from channel_newsroom.cli import main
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
            "X-Panel-Token": self.server.access_token,
            "X-CSRF-Token": token,
            "Content-Type": "application/json",
        }

    def queue(self):
        code, _, data = self.request(
            "GET", "/api/drafts", headers={"X-Panel-Token": self.server.access_token}
        )
        self.assertEqual(code, 200)
        return json.loads(data)

    def test_only_the_current_panel_key_can_read_the_queue(self):
        with Store(self.database) as store:
            store.add("Bulletin", "", "Private draft")
        key = self.server.access_token
        allowed = self.queue()
        self.assertEqual(allowed["drafts"][0]["body"], "Private draft")
        self.assertNotIn(key, json.dumps(allowed))
        with make_server(self.database) as other:
            other_key = other.access_token
        for supplied in (None, allowed["token"], other_key):
            headers = {} if supplied is None else {"X-Panel-Token": supplied}
            code, _, data = self.request("GET", "/api/drafts", headers=headers)
            self.assertEqual(code, 403)
            self.assertEqual(json.loads(data), {"error": "forbidden"})
        code, _, _ = self.request("GET", f"/api/drafts?access={key}")
        self.assertEqual(code, 403)
        for path in ("/", "/panel.js"):
            _, headers, data = self.request("GET", path)
            for secret in (key, allowed["token"], "Private draft"):
                self.assertNotIn(secret, str(headers))
                self.assertNotIn(secret.encode(), data)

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

    def test_stale_review_is_rejected_even_when_only_the_body_changed(self):
        with Store(self.database) as store:
            draft_id = store.add("Bulletin", "", "First  line")["id"]
            store.review(draft_id, "return")
        queue = self.queue()
        revision = queue["drafts"][0]["revision"]
        path = f"/api/drafts/{draft_id}/review"
        token = queue["token"]
        code, updated = self.post(
            path,
            token,
            {"action": "return", "body": "First line", "revision": revision},
        )
        self.assertEqual(code, 200)
        code, _ = self.post(
            path,
            token,
            {"action": "approve", "body": "First  line", "revision": revision},
        )
        self.assertEqual(code, 409)
        self.assertEqual(self.queue()["drafts"], [updated["draft"]])
        code, approved = self.post(
            path, token, {"action": "approve", "revision": updated["draft"]["revision"]}
        )
        self.assertEqual(code, 200)
        self.assertEqual(approved["draft"]["body"], "First line")

    def test_large_database_ids_remain_exact_in_browser(self):
        with Store(self.database) as store:
            first = store.add("One", "", "First")["id"]
            second = store.add("Two", "", "Second")["id"]
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("UPDATE drafts SET id=id+?", (2**53 - first,))
        queue = self.queue()
        second_id = str(2**53 + second - first)
        self.assertEqual([d["id"] for d in queue["drafts"]], [second_id, str(2**53)])
        path = f"/api/drafts/{second_id}/review"
        code, data = self.post(path, queue["token"], {"action": "approve"})
        self.assertEqual(code, 200)
        self.assertEqual(data["draft"]["id"], second_id)
        self.assertEqual(data["draft"]["title"], "Two")
        self.assertEqual(self.queue()["drafts"][1]["status"], "draft")

    def test_host_origin_and_token_are_required(self):
        code, _, body = self.request(
            "GET",
            "/api/drafts",
            headers={"Host": "example.com", "X-Panel-Token": self.server.access_token},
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
            ("X-Panel-Token", token),
            ("X-Panel-Token", None),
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


class PanelStartupTests(unittest.TestCase):
    def launch(self, command, *flags, browser=None):
        out, err = io.StringIO(), io.StringIO()
        with (
            tempfile.TemporaryDirectory() as directory,
            patch(
                "channel_newsroom.panel.PanelServer.serve_forever", autospec=True
            ) as run,
            patch(
                "channel_newsroom.cli.webbrowser.open", side_effect=browser
            ) as open_url,
            redirect_stdout(out),
            redirect_stderr(err),
        ):
            code = main(["--data-dir", directory, command, "--port", "0", *flags])
            launch_url = open_url.call_args.args[0] if open_url.called else None
            server = run.call_args.args[0] if run.called else None
        return code, server, launch_url, out.getvalue().strip(), err.getvalue()

    def test_only_explicit_print_link_exposes_key_to_terminal(self):
        for command in ("serve", "demo"):
            for flags in ((), ("--open",), ("--print-link",)):
                with self.subTest(command=command, flags=flags):
                    code, server, opened, out, err = self.launch(command, *flags)
                    self.assertEqual(code, 0)
                    base = f"http://127.0.0.1:{server.server_port}/"
                    link = f"{base}#access={server.access_token}"
                    self.assertEqual(opened, link if "--open" in flags else None)
                    self.assertEqual(out, link if "--print-link" in flags else base)
                    self.assertNotIn(server.access_token, err)

    def test_browser_error_gives_private_fallback(self):
        def launch_error(link):
            raise OSError(f"Cannot open {link}")

        for failure in (lambda link: False, launch_error):
            code, server, opened, out, err = self.launch(
                "serve", "--open", browser=failure
            )
            self.assertEqual(code, 1)
            self.assertIsNone(server)
            self.assertNotIn(opened.split("access=")[1], out + err)
            self.assertIn("--print-link", err)
            code, server, opened, out, err = self.launch(
                "serve", "--open", "--print-link", browser=failure
            )
            self.assertEqual(code, 0)
            self.assertEqual(opened, out)
            self.assertNotIn(server.access_token, err)
