import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from channel_newsroom.cli import main

_TOKEN = "123456:synthetic_token_only_0000"
_CHAT = "@example_news"
_BODY = 'Сводка с эмодзи 🌱\n"Цитата" \\ и <теги> & ссылки.'


def _response(body):
    response = io.BytesIO(body)
    response.status = 200
    return response


def _http_error(status, body):
    return HTTPError(
        "https://api.telegram.org/", status, "test reply", {}, io.BytesIO(body)
    )


def _receipt(message_id):
    return _response(
        json.dumps(
            {
                "ok": True,
                "result": {
                    "message_id": message_id,
                    "date": 1700000000,
                    "chat": {
                        "id": -1001234567890,
                        "type": "channel",
                        "title": "Example",
                    },
                    "text": _BODY,
                },
            }
        ).encode()
    )


class DeliveryTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.queue = self.root / "news"
        token = patch.dict(os.environ, {"TELEGRAM_BOT_TOKEN": _TOKEN})
        token.start()
        self.addCleanup(token.stop)
        transport = patch("channel_newsroom.delivery.build_opener")
        self.build_opener = transport.start()
        self.addCleanup(transport.stop)
        network = patch(
            "socket.socket.connect", side_effect=AssertionError("unexpected network")
        )
        network.start()
        self.addCleanup(network.stop)
        self.open = self.build_opener.return_value.open
        self.open.side_effect = AssertionError("an unexpected Telegram request")

    def _invoke(self, *args, queue=None):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(["--data-dir", str(queue or self.queue), *args])
        output = stdout.getvalue()
        return code, json.loads(output) if output else None, stderr.getvalue()

    def _ingest(self, body=_BODY):
        source = self.root / "drafts.json"
        source.write_text(
            json.dumps(
                [
                    {
                        "title": "Редакторский заголовок",
                        "source_url": "https://example.invalid/story",
                        "body": body,
                    }
                ],
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        code, result, stderr = self._invoke("ingest", str(source))
        self.assertEqual((code, stderr), (0, ""))
        self.assertEqual(result["errors"], [])
        self.assertEqual(len(result["draft_ids"]), 1)
        return str(result["draft_ids"][0])

    def _approve(self, draft):
        code, result, stderr = self._invoke("approve", draft)
        self.assertEqual((code, stderr), (0, ""))
        self.assertEqual(result["status"], "approved")

    def _send(self, draft, queue=None):
        return self._invoke("send", draft, "--chat-id", _CHAT, queue=queue)

    def _assert_restart_blocks_send(self, draft, status):
        # A fresh interpreter has no mock or queue state from the previous invocation.
        # Abort if it ever reaches the transport, keeping the child offline too.
        driver = (
            "import runpy; "
            "from unittest.mock import patch; "
            "guard = patch('channel_newsroom.delivery.build_opener', "
            "side_effect=AssertionError('unexpected transport call')); "
            "guard.start(); "
            "patch('socket.socket.connect', "
            "side_effect=AssertionError('unexpected network')).start(); "
            "runpy.run_module('channel_newsroom', run_name='__main__', alter_sys=True)"
        )
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                driver,
                "--data-dir",
                str(self.queue),
                "send",
                draft,
                "--chat-id",
                _CHAT,
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn(f"in status {status}", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_ingest_review_preview_and_send_utf8_json_once(self):
        draft = self._ingest()
        self.assertEqual(self._invoke("preview", draft)[0], 1)
        self.assertEqual(self._send(draft)[0], 1)
        self.build_opener.assert_not_called()
        self._approve(draft)
        self.assertEqual(
            self._invoke("preview", draft), (0, {"id": int(draft), "text": _BODY}, "")
        )

        self.open.side_effect = None
        self.open.return_value = _receipt(42)
        receipt = {
            "id": int(draft),
            "status": "sent",
            "destination": _CHAT,
            "message_id": 42,
        }
        self.assertEqual(self._send(draft), (0, receipt, ""))
        self.open.assert_called_once()
        request = self.open.call_args.args[0]
        self.assertEqual(
            request.full_url, f"https://api.telegram.org/bot{_TOKEN}/sendMessage"
        )
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.get_header("Content-type"), "application/json")
        self.assertIn("🌱".encode("utf-8"), request.data)
        self.assertEqual(
            json.loads(request.data.decode("utf-8")),
            {
                "chat_id": _CHAT,
                "text": _BODY,
                "link_preview_options": {"is_disabled": True},
            },
        )

        self._assert_restart_blocks_send(draft, "sent")
        code, drafts, stderr = self._invoke("list")
        self.assertEqual((code, stderr), (0, ""))
        self.assertEqual({key: drafts[0][key] for key in receipt}, receipt)

    def test_confirmed_rejection_requires_return_and_new_approval(self):
        draft = self._ingest()
        self._approve(draft)
        self.open.side_effect = _http_error(403, b'{"ok":false,"error_code":403}')
        self.assertEqual(
            self._send(draft),
            (
                1,
                {
                    "id": int(draft),
                    "status": "rejected",
                    "destination": _CHAT,
                    "message_id": None,
                },
                "",
            ),
        )

        self._assert_restart_blocks_send(draft, "rejected")
        self.assertEqual(self._invoke("approve", draft)[0], 1)
        self.assertEqual(self._invoke("return", draft)[1]["status"], "returned")
        self.assertEqual(self._send(draft)[0], 1)
        self.open.assert_called_once()

        self._approve(draft)
        self.open.side_effect = None
        self.open.return_value = _receipt(43)
        self.assertEqual(self._send(draft)[1]["message_id"], 43)
        self.assertEqual(self.open.call_count, 2)

    def test_uncertain_outcomes_cannot_be_returned_or_retried(self):
        cases = {
            "transport error": URLError("temporary network failure"),
            "malformed JSON": _response(b'{"ok":'),
            "mismatched error": _http_error(403, b'{"ok":false,"error_code":401}'),
            "HTTP 5xx": _http_error(502, b'{"ok":false,"error_code":502}'),
            "invalid receipt": _receipt(True),
            "receipt outside SQLite range": _receipt(2**63),
            "missing destination": _response(b'{"ok":true,"result":{"message_id":12}}'),
            "transport ValueError": ValueError(
                f"failure after posting via bot{_TOKEN}"
            ),
        }
        for label, reply in cases.items():
            with self.subTest(label=label):
                draft = self._ingest(body=f"Bulletin for {label}.")
                self._approve(draft)
                self.open.reset_mock()
                self.open.side_effect = [reply]
                code, result, stderr = self._send(draft)
                self.assertEqual(code, 1)
                self.assertEqual(
                    result,
                    {
                        "id": int(draft),
                        "status": "uncertain",
                        "destination": _CHAT,
                        "message_id": None,
                    },
                )
                self.assertIn("Check Telegram", stderr)
                self.assertNotIn(_TOKEN, stderr)
                self.assertNotIn("failure after posting", stderr)
                self.assertEqual(self._invoke("return", draft)[0], 1)
                self.assertEqual(self._invoke("approve", draft)[0], 1)
                self._assert_restart_blocks_send(draft, "uncertain")
                self.open.assert_called_once()

    def test_interrupted_send_stays_claimed_after_restart(self):
        draft = self._ingest()
        self._approve(draft)
        self.open.side_effect = KeyboardInterrupt
        with self.assertRaises(KeyboardInterrupt):
            self._send(draft)
        self.open.assert_called_once()
        self._assert_restart_blocks_send(draft, "sending")

    def test_demo_cannot_send_an_approved_draft(self):
        with patch("channel_newsroom.cli._serve"):
            self.assertEqual(self._invoke("demo"), (0, None, ""))
        demo_queue = self.queue / "demo"
        self.assertEqual(
            self._invoke("approve", "1", queue=demo_queue)[1]["status"], "approved"
        )
        code, result, stderr = self._send("1", queue=demo_queue)
        self.assertEqual((code, result), (1, None))
        self.assertIn("synthetic demo drafts cannot be sent", stderr)
        self.build_opener.assert_not_called()
        self.assertEqual(
            self._invoke("list", queue=demo_queue)[1][-1]["status"], "approved"
        )

        copy = self.root / "copied-demo"
        copy.mkdir()
        shutil.copyfile(demo_queue / "newsroom.sqlite3", copy / "newsroom.sqlite3")
        code, result, stderr = self._send("1", queue=copy)
        self.assertEqual((code, result), (1, None))
        self.assertIn("synthetic demo drafts cannot be sent", stderr)
        self.build_opener.assert_not_called()

    def test_demo_collision_preserves_working_drafts_and_delivery(self):
        root = self.queue
        self.queue = root / "demo"
        draft = self._ingest()
        self._approve(draft)
        with patch("channel_newsroom.cli._serve") as serve:
            code, _, stderr = self._invoke("demo", queue=root)
            self.assertEqual(code, 1)
            self.assertIn("working queue", stderr)
            serve.assert_not_called()
        self.assertEqual(len(self._invoke("list")[1]), 1)
        self.open.side_effect = None
        self.open.return_value = _receipt(55)
        self.assertEqual(self._send(draft)[1]["message_id"], 55)

    def test_plain_text_limit_counts_unicode_characters(self):
        for length, code in ((4096, 0), (4097, 1)):
            draft = self._ingest(body="🌱" * length)
            self._approve(draft)
            self.assertEqual(self._invoke("preview", draft)[0], code)
        self.assertEqual(self._send(draft)[0], 1)
        self.open.assert_not_called()


if __name__ == "__main__":
    unittest.main()
