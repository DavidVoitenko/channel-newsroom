import http.client
import io
import json
import sqlite3
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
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
        self.start_server()

    def start_server(self, **options):
        self.server = make_server(self.database, **options)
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

    def queue(self, suffix=""):
        code, _, data = self.request(
            "GET",
            "/api/drafts" + suffix,
            headers={"X-Panel-Token": self.server.access_token},
        )
        self.assertEqual(code, 200)
        return json.loads(data)

    telegram_token = "123456:synthetic_token_only_0000"
    channel = "@example_news"
    openai_key = "synthetic_key_not_a_credential"

    def configure(self, **options):
        state = self.queue()
        token = state["token"]
        code, result = self.post(
            "/api/settings",
            token,
            {"revision": state["settings"]["revision"], **options},
        )
        self.assertEqual(code, 200)
        return token, result["settings"]

    def prepare(self):
        token, settings = self.configure(
            chat_id=self.channel, telegram_token=self.telegram_token
        )
        initial = {"title": "Dispatch", "body": "First notes", "source_url": ""}
        code, added = self.post("/api/drafts", token, initial)
        self.assertEqual(code, 201)
        self.assertFalse(added["duplicate"])
        self.assertTrue(self.post("/api/drafts", token, initial)[1]["duplicate"])
        path = f"/api/drafts/{added['draft']['id']}"
        code, saved = self.post(
            path + "/review",
            token,
            {
                "action": "save",
                "revision": added["draft"]["revision"],
                "body": "Edited 🌱",
            },
        )
        self.assertEqual(saved["draft"]["status"], "draft")
        code, approved = self.post(
            path + "/review",
            token,
            {"action": "approve", "revision": saved["draft"]["revision"]},
        )
        self.assertEqual(code, 200)
        params = {
            "revision": approved["draft"]["revision"],
            "chat_id": settings["chat_id"],
            "settings_revision": settings["revision"],
            "confirmed": True,
        }
        return path, token, params

    @patch("channel_newsroom.providers.generate", return_value="A proposed post")
    def test_settings_are_private_and_generation_is_explicit(self, generate):
        token, settings = self.configure(
            chat_id=self.channel,
            telegram_token=self.telegram_token,
            openai_key=self.openai_key,
            provider="openai",
            model="test-model",
        )
        self.assertTrue(settings["has_telegram_token"])
        self.assertTrue(settings["has_openai_key"])
        _, unchanged = self.configure(provider="openai")
        for secret in (self.telegram_token, self.openai_key):
            self.assertNotIn(secret, json.dumps(settings))
            self.assertNotIn(secret, json.dumps(self.queue()))
            self.assertNotIn(secret.encode(), self.database.read_bytes())
        generate.assert_not_called()
        data = {
            "body": "Notes",
            "language": "en",
            "settings_revision": settings["revision"],
        }
        self.assertEqual(self.post("/api/generate", token, data)[0], 409)
        generate.assert_not_called()
        data["settings_revision"] = unchanged["revision"]
        self.assertEqual(
            self.post("/api/generate", token, data), (200, {"body": "A proposed post"})
        )
        generate.assert_called_once_with(
            provider="openai",
            api_key=self.openai_key,
            model="test-model",
            body="Notes",
            language="en",
        )
        self.assertEqual(self.queue()["drafts"], [])
        _, settings = self.configure(provider="codex")
        data["settings_revision"] = settings["revision"]
        generate.side_effect = RuntimeError(self.openai_key)
        self.assertEqual(
            self.post("/api/generate", token, data), (502, {"error": "provider_failed"})
        )
        generate.assert_called_with(
            provider="codex", api_key="", model="", body="Notes", language="en"
        )
        _, settings = self.configure(telegram_token="", openai_key="")
        self.assertFalse(settings["has_telegram_token"])
        self.assertFalse(settings["has_openai_key"])

    @patch("channel_newsroom.delivery.send_message", return_value=("sent", 145))
    def test_send_confirmation_covers_body_and_destination(self, send):
        path, token, params = self.prepare()
        for overrides in (
            {"confirmed": 1},
            {"confirmed": False},
            {"chat_id": "@channel2"},
            {"revision": ""},
        ):
            self.assertGreaterEqual(
                self.post(path + "/send", token, {**params, **overrides})[0], 400
            )
        _, settings = self.configure(chat_id="@channel2")
        self.assertEqual(self.post(path + "/send", token, params)[0], 409)
        params.update(chat_id="@channel2", settings_revision=settings["revision"])
        self.post(path + "/review", token, {"action": "return"})
        _, renewed = self.post(path + "/review", token, {"action": "approve"})
        self.assertEqual(self.post(path + "/send", token, params)[0], 409)
        send.assert_not_called()
        params["revision"] = renewed["draft"]["revision"]
        code, receipt = self.post(path + "/send", token, params)
        self.assertEqual(code, 200)
        self.assertEqual(receipt["draft"]["status"], "sent")
        self.assertEqual(receipt["draft"]["message_id"], 145)
        self.assertEqual(self.post(path + "/send", token, params)[0], 409)
        send.assert_called_once_with(self.telegram_token, "@channel2", "Edited 🌱")

    @patch("channel_newsroom.delivery.send_message")
    def test_concurrent_send_and_manual_resolution(self, send):
        path, token, params = self.prepare()
        started, release = threading.Event(), threading.Event()

        def transport(*args):
            started.set()
            release.wait(2)
            raise OSError(self.telegram_token)

        send.side_effect = transport
        with ThreadPoolExecutor(max_workers=1) as pool:
            pending = pool.submit(self.post, path + "/send", token, params)
            try:
                self.assertTrue(started.wait(2))
                self.assertEqual(self.post(path + "/send", token, params)[0], 409)
                draft = self.queue()["drafts"][0]
                resolution = {
                    "confirmed": True,
                    "revision": draft["revision"],
                    "message_id": str(2**53 + 1),
                }
                self.assertEqual(
                    self.post(path + "/resolve", token, resolution)[0], 409
                )
            finally:
                release.set()
            code, result = pending.result()
        self.assertEqual(code, 200)
        self.assertEqual(result["draft"]["status"], "uncertain")
        self.assertNotIn(self.telegram_token, json.dumps(result))
        params["revision"] = resolution["revision"] = result["draft"]["revision"]
        self.assertEqual(self.post(path + "/send", token, params)[0], 400)
        _, saved = self.post(path + "/resolve", token, resolution)
        self.assertEqual(saved["draft"]["message_id"], resolution["message_id"])
        self.assertEqual(saved["draft"]["status"], "sent")
        send.assert_called_once()

    @patch("channel_newsroom.delivery.send_message")
    @patch("channel_newsroom.providers.generate")
    def test_demo_is_isolated_and_cannot_use_work_integrations(self, generate, send):
        path, token, params = self.prepare()
        suffix = "?queue=demo"
        demo = self.queue(suffix)
        self.assertEqual(demo["queue"], "demo")
        self.assertEqual(len(demo["drafts"]), 2)
        self.assertFalse(demo["settings"]["has_telegram_token"])
        self.assertEqual(demo["settings"]["chat_id"], "")
        self.assertEqual(
            self.post(path + "/review" + suffix, token, {"action": "approve"})[0], 200
        )
        for action in (
            path + "/send",
            path + "/resolve",
            "/api/generate",
            "/api/settings",
            "/api/import",
        ):
            self.assertEqual(
                self.post(action + suffix, token, params), (403, {"error": "demo_only"})
            )
        for suffix in ("?queue=demo&queue=work", "?queue=", "?queue=typo"):
            self.assertEqual(self.post(path + "/send" + suffix, token, params)[0], 400)
        self.assertEqual(len(self.queue()["drafts"]), 1)
        self.assertEqual(self.queue()["drafts"][0]["revision"], params["revision"])
        send.assert_not_called()
        generate.assert_not_called()

    def test_language_follows_the_workspace_across_launches(self):
        token, _ = self.configure(
            telegram_token=self.telegram_token, openai_key=self.openai_key
        )
        self.assertIsNone(self.queue()["language"])
        values = {"language": "uk"}
        self.assertEqual(
            self.post("/api/language?queue=demo", token, values), (200, values)
        )
        self.assertEqual(
            self.post("/api/language", token, {"language": "unknown"})[0], 400
        )
        original_port = self.port
        self.start_server(allow_exit=True)
        self.assertNotEqual(self.port, original_port)
        queue = self.queue()
        self.assertEqual(queue["language"], "uk")
        self.assertEqual(self.queue("?queue=demo")["language"], "uk")
        self.assertFalse(queue["settings"]["has_openai_key"])
        self.assertFalse(queue["settings"]["has_telegram_token"])
        self.assertTrue(queue["can_exit"])
        self.assertEqual(self.post("/api/exit", token, {})[0], 403)
        self.assertEqual(self.post("/api/exit", queue["token"], {}), (200, {}))

    def test_snapshot_import_uses_a_larger_request_limit(self):
        token = self.queue()["token"]
        text = json.dumps([{"body": "a" * 20_000, "title": str(i)} for i in range(4)])
        self.assertEqual(
            self.post("/api/import", token, {"text": text}),
            (200, {"added": 4, "duplicates": 0, "skipped": 0}),
        )
        self.assertEqual(
            self.post("/api/import", token, {"text": " " * 1_000_001}),
            (400, {"error": "invalid_snapshot"}),
        )
        self.assertEqual(len(self.queue()["drafts"]), 4)
        self.assertFalse(self.queue()["can_exit"])
        self.assertEqual(self.post("/api/exit", token, {})[0], 404)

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
