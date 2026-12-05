import hmac
import json
import re
import secrets
import sqlite3
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from pathlib import Path

from .store import ReviewConflict, Store, review_revision

MAX_BODY_BYTES = 64 * 1024
STATIC_FILES = {
    "/": ("panel.html", "text/html; charset=utf-8"),
    "/panel.js": ("panel.js", "text/javascript; charset=utf-8"),
}
REVIEW_PATH = re.compile(r"/api/drafts/([1-9][0-9]{0,18})/review")
CSP = (
    "default-src 'none'; script-src 'self'; connect-src 'self'; "
    "base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
)


class RequestError(Exception):
    def __init__(self, status: HTTPStatus, code: str):
        self.status = status
        self.code = code


def _panel_draft(draft):
    draft["revision"] = review_revision(draft)
    for field in ("id", "message_id"):
        value = draft[field]
        if value is not None and value >= 2**53:
            draft[field] = str(value)
    return draft


class PanelServer(ThreadingHTTPServer):
    def __init__(self, port, handler):
        self.access_token = secrets.token_urlsafe(32)
        super().__init__(("127.0.0.1", port), handler)


def make_server(database: Path, port: int = 0) -> PanelServer:
    """Create the local panel server. The caller owns its lifecycle."""
    database = Path(database)
    csrf_token = secrets.token_urlsafe(32)

    class Handler(BaseHTTPRequestHandler):
        timeout = 5

        def log_message(self, format, *args):
            pass

        def _send(self, status, data, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Security-Policy", CSP)
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "same-origin")
            self.end_headers()
            self.wfile.write(data)

        def _json(self, status, payload):
            self._send(status, json.dumps(payload).encode("utf-8"), "application/json")

        def send_error(self, code, message=None, explain=None):
            self._json(code, {"error": "http_error"})

        def _check_host(self):
            port = self.server.server_port
            expected = "127.0.0.1" if port == 80 else f"127.0.0.1:{port}"
            if self.headers.get_all("Host") != [expected]:
                raise RequestError(HTTPStatus.FORBIDDEN, "forbidden")
            return expected

        def _check_token(self, name, expected):
            tokens = self.headers.get_all(name) or []
            if len(tokens) != 1 or not hmac.compare_digest(
                tokens[0].encode("latin-1"), expected.encode("ascii")
            ):
                raise RequestError(HTTPStatus.FORBIDDEN, "forbidden")

        def _check_mutation(self, host):
            self._check_token("X-Panel-Token", self.server.access_token)
            if self.headers.get_all("Origin") != [f"http://{host}"]:
                raise RequestError(HTTPStatus.FORBIDDEN, "forbidden")
            self._check_token("X-CSRF-Token", csrf_token)

        def _read_json(self):
            if self.headers.get_all("Transfer-Encoding"):
                raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request")
            types = self.headers.get_all("Content-Type") or []
            if len(types) != 1 or self.headers.get_content_type() != "application/json":
                raise RequestError(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, "invalid_request")
            lengths = self.headers.get_all("Content-Length") or []
            if len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,10}", lengths[0]):
                raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request")
            length = int(lengths[0])
            if length > MAX_BODY_BYTES:
                raise RequestError(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "too_large")
            try:
                raw = self.rfile.read(length)
                if len(raw) != length:
                    raise ValueError
                data = json.loads(raw.decode("utf-8"))
                if not isinstance(data, dict):
                    raise ValueError
                return data
            except (ValueError, RecursionError, TimeoutError) as error:
                raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request") from error

        def do_GET(self):
            try:
                self._check_host()
                path = self.path.partition("?")[0]
                if path in STATIC_FILES:
                    filename, content_type = STATIC_FILES[path]
                    data = files(__package__).joinpath("static", filename).read_bytes()
                    self._send(HTTPStatus.OK, data, content_type)
                elif path == "/api/drafts":
                    self._check_token("X-Panel-Token", self.server.access_token)
                    with Store(database) as store:
                        drafts = [_panel_draft(d) for d in store.list_drafts()]
                    self._json(HTTPStatus.OK, {"drafts": drafts, "token": csrf_token})
                else:
                    raise RequestError(HTTPStatus.NOT_FOUND, "not_found")
            except RequestError as error:
                self._json(error.status, {"error": error.code})
            except sqlite3.Error:
                self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "storage_error"})

        def do_POST(self):
            try:
                host = self._check_host()
                self._check_mutation(host)
                path = self.path.partition("?")[0]
                review = REVIEW_PATH.fullmatch(path)
                if path != "/api/drafts" and review is None:
                    raise RequestError(HTTPStatus.NOT_FOUND, "not_found")
                data = self._read_json()
                with Store(database) as store:
                    if review is None:
                        if set(data) != {"title", "source_url", "body"}:
                            raise RequestError(
                                HTTPStatus.BAD_REQUEST, "invalid_request"
                            )
                        draft = store.add(
                            _field(data, "title"),
                            _field(data, "source_url"),
                            _field(data, "body"),
                        )
                        status = HTTPStatus.CREATED
                    else:
                        if set(data) - {"action", "body", "revision"}:
                            raise RequestError(
                                HTTPStatus.BAD_REQUEST, "invalid_request"
                            )
                        action = _field(data, "action")
                        if action not in {"approve", "return"}:
                            raise RequestError(
                                HTTPStatus.BAD_REQUEST, "invalid_request"
                            )
                        body = (
                            _field(data, "body")
                            if data.get("body") is not None
                            else None
                        )
                        draft_id = int(review[1])
                        if draft_id > 2**63 - 1:
                            raise RequestError(HTTPStatus.NOT_FOUND, "not_found")
                        try:
                            store.get(draft_id)
                        except ValueError as error:
                            raise RequestError(
                                HTTPStatus.NOT_FOUND, "not_found"
                            ) from error
                        revision = (
                            _field(data, "revision") if "revision" in data else None
                        )
                        draft = store.review(draft_id, action, body, revision=revision)
                        status = HTTPStatus.OK
                self._json(status, {"draft": _panel_draft(draft)})
            except RequestError as error:
                self._json(error.status, {"error": error.code})
            except ReviewConflict:
                self._json(HTTPStatus.CONFLICT, {"error": "invalid_draft"})
            except ValueError:
                self._json(HTTPStatus.BAD_REQUEST, {"error": "invalid_draft"})
            except sqlite3.Error:
                self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "storage_error"})

    return PanelServer(port, Handler)


def _field(data, name):
    value = data.get(name)
    if not isinstance(value, str):
        raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as error:
        raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request") from error
    return value
