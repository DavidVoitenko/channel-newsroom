import io
import json
import os
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.request import Request

from channel_newsroom.cli import main


class TelegramHTTPTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        token = "123456:synthetic_token_only_0000"
        self.chat = -1001234567890
        self.attempts = []
        self.refusal = {
            "ok": False,
            "error_code": 429,
            "description": "Too Many Requests: retry after 60",
            "parameters": {"retry_after": 60},
        }
        self.success = {
            "ok": True,
            "result": {
                "message_id": 34,
                "date": 1700000000,
                "chat": {"type": "channel", "title": "Local bulletin", "id": self.chat},
                "text": "Bulletin 🌱",
            },
        }
        case = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                case.attempts.append(json.loads(body))
                status, result, missing_bytes = case.reply
                data = json.dumps(result).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data) + missing_bytes))
                self.end_headers()
                self.wfile.write(data)

        server = self.enterContext(HTTPServer(("127.0.0.1", 0), Handler))
        thread = threading.Thread(
            target=server.serve_forever, kwargs={"poll_interval": 0.02}
        )
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)

        def redirect_to_stub(url, **kwargs):
            self.assertEqual(url, f"https://api.telegram.org/bot{token}/sendMessage")
            return Request(
                f"http://127.0.0.1:{server.server_port}/sendMessage", **kwargs
            )

        self.enterContext(patch("channel_newsroom.delivery.Request", redirect_to_stub))
        self.enterContext(patch.dict(os.environ, {"TELEGRAM_BOT_TOKEN": token}))

    def call(self, expected, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["--data-dir", str(self.root), *args])
        self.assertEqual(code, expected, (out.getvalue(), err.getvalue()))
        if out.getvalue():
            return json.loads(out.getvalue())

    def approve(self, title):
        source = self.root / "drafts.json"
        source.write_text(
            json.dumps([{"title": title, "body": "Bulletin 🌱"}]), encoding="utf-8"
        )
        draft_id = str(self.call(0, "ingest", str(source))["draft_ids"][0])
        self.call(0, "approve", draft_id)
        return draft_id

    def send(self, code, draft_id, chat=None):
        return self.call(code, "send", draft_id, "--chat-id", str(chat or self.chat))

    def test_rate_limit_requires_review_before_next_attempt(self):
        draft_id = self.approve("News")
        self.reply = 429, self.refusal, 0
        self.assertEqual(self.send(1, draft_id)["status"], "rejected")
        self.send(1, draft_id)
        self.assertEqual(len(self.attempts), 1)
        self.assertEqual(self.attempts[0]["text"], "Bulletin 🌱")
        self.call(0, "return", draft_id)
        self.call(0, "approve", draft_id)
        self.reply = 200, self.success, 0
        receipt = self.send(0, draft_id)
        self.assertEqual((receipt["status"], receipt["message_id"]), ("sent", 34))
        self.send(1, draft_id)
        self.assertEqual(len(self.attempts), 2)

    def test_incomplete_response_and_wrong_destination_require_resolution(self):
        for label, reply, target in (
            ("truncated rejection", (429, self.refusal, 10), self.chat),
            ("truncated success", (200, self.success, 10), self.chat),
            ("wrong destination", (200, self.success, 0), self.chat - 1),
        ):
            with self.subTest(label=label):
                self.reply = reply
                draft_id = self.approve(label)
                self.assertEqual(self.send(1, draft_id, target)["status"], "uncertain")
                self.send(1, draft_id, target)
                self.call(1, "return", draft_id)
                self.call(1, "resolve", draft_id, "--message-id", str(2**63))
                receipt = self.call(0, "resolve", draft_id, "--message-id", "55")
                self.assertEqual(receipt["message_id"], 55)
                self.send(1, draft_id, target)
        self.assertEqual(len(self.attempts), 3)
