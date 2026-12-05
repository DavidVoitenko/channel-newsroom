"""Provider boundary tests with synthetic local HTTP and CLI implementations."""

import json
import os
import sys
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch

from channel_newsroom import providers as p


def generate(provider="openai", **options):
    args = {
        "model": p.DEFAULT_MODEL,
        "api_key": "synthetic",
        "body": "Заметка $(draft)",
        "language": "uk",
    }
    return p.generate(provider=provider, **(args | options))


def answer(body):
    return {
        "status": "completed",
        "output": [
            {"type": "reasoning"},
            {
                "type": "message",
                "role": "assistant",
                "status": "completed",
                "content": [
                    {"type": "output_text", "text": json.dumps({"text": body})}
                ],
            },
        ],
    }


class ResponsesTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.status = 200
        self.raw = json.dumps(answer("Новина")).encode()
        case = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                data = self.rfile.read(int(self.headers["Content-Length"]))
                case.calls.append(
                    (self.path, self.headers["Authorization"], json.loads(data))
                )
                self.send_response(case.status)
                if case.status == 302:
                    self.send_header("Location", "/redirect")
                self.send_header("Content-Length", str(len(case.raw)))
                self.end_headers()
                self.wfile.write(case.raw)

            def do_GET(self):
                case.calls.append(self.path)
                self.send_response(404)
                self.end_headers()

        server = self.enterContext(ThreadingHTTPServer(("127.0.0.1", 0), Handler))
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/v1/responses"
        self.enterContext(patch.object(p, "_ENDPOINT", url))

    def test_one_structured_request(self):
        self.assertEqual(generate(model="synthetic-model"), "Новина")
        [(path, auth, data)] = self.calls
        self.assertEqual(path, "/v1/responses")
        self.assertEqual(auth, "Bearer synthetic")
        self.assertEqual(data["model"], "synthetic-model")
        self.assertFalse(data["store"])
        self.assertFalse(data.get("tools"))
        self.assertTrue(data["text"]["format"]["strict"])
        self.assertEqual(data["input"][0]["role"], "developer")
        self.assertEqual(
            json.loads(data["input"][1]["content"]),
            {"language": "Ukrainian", "notes": "Заметка $(draft)"},
        )

    def test_no_redirect_retry_or_upstream_error_details(self):
        self.raw = b"private material"
        for status, code in [
            (302, "openai_failed"),
            (401, "openai_auth"),
            (429, "openai_limit"),
        ]:
            self.status = status
            self.calls.clear()
            with self.assertRaisesRegex(p.ProviderError, "^" + code + "$"):
                generate()
            self.assertEqual(len(self.calls), 1)

    def test_invalid_results_are_never_drafts(self):
        refusal = answer("")
        refusal["output"][1]["content"] = [{"type": "refusal", "refusal": "synthetic"}]
        for data in [
            answer("partial") | {"status": "incomplete"},
            refusal,
            answer(" "),
            answer("a" * 4097),
            answer("\ud800"),
            {"output": [None]},
            [],
            answer("a" * p._MAX_RESPONSE_BYTES),
        ]:
            self.raw = json.dumps(data).encode()
            with self.assertRaisesRegex(p.ProviderError, "^generation_invalid$"):
                generate()

    def test_invalid_input_stops_before_http(self):
        for options in [
            {"api_key": "key\r\nheader"},
            {"model": ""},
            {"language": {}},
            {"body": ""},
            {"body": "a" * 20_001},
            {"provider": "other"},
        ]:
            with self.assertRaises(ValueError):
                generate(**options)
        self.assertEqual(self.calls, [])


class CodexTests(unittest.TestCase):
    def fake_cli(self, program):
        args = p._codex_args()
        self.enterContext(
            patch.object(p, "_codex_path", return_value=Path(sys.executable))
        )
        self.enterContext(
            patch.object(p, "_codex_args", return_value=["-c", program, *args])
        )

    def test_stdin_flags_private_workdir_environment_and_cleanup(self):
        self.fake_cli("""
import json, os, sys
from pathlib import Path
assert sys.argv[1] == "exec"
assert sys.argv[-1] == "-"
assert "--ignore-user-config" in sys.argv and "--ephemeral" in sys.argv
assert 'default_permissions="newsroom"' in sys.argv
assert 'approval_policy="never"' in sys.argv
assert 'web_search="disabled"' in sys.argv
assert "shell_tool" in sys.argv
assert "synthetic" not in str(sys.argv)
assert "draft)" not in str(sys.argv)
assert "TELEGRAM_BOT_TOKEN" not in os.environ and "OPENAI_API_KEY" not in os.environ
data = json.load(sys.stdin.buffer)
assert data["notes"].endswith(" $(draft)") and data["language"] == "Ukrainian"
assert Path.cwd().name.startswith("newsroom-")
assert json.loads(Path("schema.json").read_text())["required"] == ["text"]
print(json.dumps({"text":str(Path.cwd())}))
""")
        with patch.dict(
            os.environ, TELEGRAM_BOT_TOKEN="synthetic", OPENAI_API_KEY="synthetic"
        ):
            workdir = generate("codex")
        self.assertFalse(Path(workdir).exists())

    def test_missing_cli(self):
        with patch.object(p, "_codex_path", return_value=None):
            self.assertFalse(p.codex_available())
            with self.assertRaisesRegex(p.ProviderError, "^codex_unavailable$"):
                generate("codex")

    def test_timeout(self):
        self.fake_cli("import time; time.sleep(10)")
        with (
            patch.object(p, "_TIMEOUT", 0.1),
            self.assertRaisesRegex(p.ProviderError, "^generation_timeout$"),
        ):
            generate("codex")

    def test_exit_error_hides_output(self):
        self.fake_cli("import sys; print('private'); sys.exit('private')")
        with self.assertRaisesRegex(p.ProviderError, "^codex_failed$"):
            generate("codex")

    def test_invalid_cli_output(self):
        self.fake_cli("print('status, not a message')")
        with self.assertRaisesRegex(p.ProviderError, "^generation_invalid$"):
            generate("codex")

    def test_desktop_discovery_ignores_relative_path_entries(self):
        with (
            TemporaryDirectory() as tmp,
            patch.dict(os.environ, PATH=".", LOCALAPPDATA=tmp),
        ):
            home = Path(tmp)
            with patch.object(Path, "home", return_value=home):
                self.assertNotIn(Path("."), p._search_dirs())
                if sys.platform == "win32":
                    binary = home / "Programs/OpenAI/Codex/bin/codex.exe"
                else:
                    binary = home / ".local/bin/codex"
                binary.parent.mkdir(parents=True)
                binary.touch(mode=0o700)
                self.assertEqual(p._codex_path(), binary)
