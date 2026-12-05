import hmac
import json
import re
import secrets
import sqlite3
import threading
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from pathlib import Path
from urllib.parse import parse_qs

from . import delivery, intake, providers
from .store import ReviewConflict, Store, pristine_sample, review_revision

MAX_BODY_BYTES = 64 * 1024
MAX_IMPORT_BYTES = 6 * 1_000_000 + 1024
STATIC_FILES = {
    "/": ("panel.html", "text/html; charset=utf-8"),
    "/panel.js": ("panel.js", "text/javascript; charset=utf-8"),
    "/labels.js": ("labels.js", "text/javascript; charset=utf-8"),
    "/panel-transport.js": ("panel-transport.js", "text/javascript; charset=utf-8"),
    "/panel.css": ("panel.css", "text/css; charset=utf-8"),
}
DRAFT_PATH = re.compile(r"/api/drafts/([1-9][0-9]{0,18})/(review|send|resolve)")
CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src data:; connect-src 'self'; "
    "base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
)


class RequestError(Exception):
    def __init__(self, status: HTTPStatus, code: str):
        self.status = status
        self.code = code


def _fields(data, required, optional=()):
    if required - data.keys() or data.keys() - required - set(optional):
        raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request")


@dataclass(frozen=True, repr=False)
class Settings:
    revision: str = field(default_factory=lambda: secrets.token_hex(16))
    chat_id: str = ""
    telegram_token: str = ""
    provider: str = "manual"
    model: str = providers.DEFAULT_MODEL
    openai_key: str = ""

    def check_revision(self, revision):
        if revision != self.revision:
            raise RequestError(HTTPStatus.CONFLICT, "settings_changed")

    def updated(self, data):
        settings_fields = {
            "chat_id",
            "telegram_token",
            "provider",
            "model",
            "openai_key",
        }
        _fields(data, {"revision"}, settings_fields)
        self.check_revision(_field(data, "revision"))
        updates = {k: _field(data, k).strip() for k in settings_fields & data.keys()}
        if updates.get("model") == "":
            updates["model"] = providers.DEFAULT_MODEL
        updated = replace(self, revision=secrets.token_hex(16), **updates)
        try:
            if updated.provider not in {"manual", "openai", "codex"}:
                raise ValueError
            if updated.telegram_token:
                delivery.validate_token(updated.telegram_token)
            if updated.chat_id:
                delivery.validate_chat_id(updated.chat_id)
            if updated.openai_key:
                providers.validate_api_key(updated.openai_key)
            providers.validate_model(updated.model)
        except ValueError as error:
            raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_settings") from error
        return updated

    def public(self, *, demo=False):
        return {
            "revision": self.revision,
            "chat_id": self.chat_id,
            "has_telegram_token": bool(self.telegram_token),
            "provider": self.provider,
            "model": self.model,
            "has_openai_key": bool(self.openai_key),
            "codex_available": not demo and providers.codex_available(),
        }


class Workspace:
    """One process shares settings between tabs. Each request selects its own queue."""

    def __init__(self, path):
        self.path = path
        with Store(path) as store:
            if (path.parent / ".synthetic-demo").is_file():
                store.mark_demo()
            self.demo_only = store.is_demo()
            self.language = store.language()
        self.settings = Settings()
        self.lock = threading.Lock()
        self.sending = set()
        self.demo_seeded = False

    @contextmanager
    def queue(self, query):
        default = "demo" if self.demo_only else "work"
        choices = parse_qs(query, keep_blank_values=True).get("queue", [default])
        if choices not in (["demo"], ["work"]):
            raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request")
        demo = choices == ["demo"]
        path = self.path
        seed = demo and not self.demo_only
        if seed:
            path = path.parent / "demo" / path.name
            path.parent.mkdir(mode=0o700, exist_ok=True)
            if path.exists() and path.samefile(self.path):
                raise RequestError(HTTPStatus.CONFLICT, "storage_error")
        with Store(path) as store:
            if (path.parent / ".synthetic-demo").is_file():
                store.mark_demo()
            if seed and not self.demo_seeded:
                try:
                    store.seed_demo()
                except ValueError as error:
                    raise RequestError(HTTPStatus.CONFLICT, "storage_error") from error
                self.demo_seeded = True
            if store.is_demo() != demo or (self.demo_only and not demo):
                raise RequestError(HTTPStatus.FORBIDDEN, "demo_only")
            yield store, demo

    def generate(self, data):
        _fields(data, {"body", "language", "settings_revision"})
        settings = self.settings
        settings.check_revision(_field(data, "settings_revision"))
        openai = settings.provider == "openai"
        if settings.provider == "manual" or (openai and not settings.openai_key):
            raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_settings")
        body = _field(data, "body")
        language = _field(data, "language")
        try:
            return providers.generate(
                provider=settings.provider,
                model=settings.model if openai else "",
                api_key=settings.openai_key if openai else "",
                body=body,
                language=language,
            )
        except providers.ProviderError as error:
            raise RequestError(HTTPStatus.BAD_GATEWAY, error.code) from error
        except ValueError:
            raise
        except Exception as error:
            raise RequestError(HTTPStatus.BAD_GATEWAY, "provider_failed") from error

    def send(self, store, draft_id, data):
        _fields(data, {"revision", "settings_revision", "chat_id", "confirmed"})
        if data["confirmed"] is not True:
            raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request")
        # Claim exactly the approved revision under the same settings the editor saw.
        # Release both locks before entering the network transport.
        with self.lock:
            settings = self.settings
            settings.check_revision(_field(data, "settings_revision"))
            if not (settings.chat_id and settings.telegram_token):
                raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_settings")
            if _field(data, "chat_id") != settings.chat_id:
                raise RequestError(HTTPStatus.CONFLICT, "settings_changed")
            draft = delivery.begin_delivery(
                store,
                draft_id,
                settings.telegram_token,
                settings.chat_id,
                revision=_field(data, "revision"),
            )
            self.sending.add(draft_id)
        try:
            return delivery.complete_delivery(store, draft, settings.telegram_token)
        finally:
            with self.lock:
                self.sending.discard(draft_id)

    def resolve(self, store, draft_id, data):
        _fields(data, {"revision", "message_id", "confirmed"})
        message_id = _field(data, "message_id")
        if data["confirmed"] is not True or not re.fullmatch(
            r"[1-9][0-9]{0,18}", message_id
        ):
            raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request")
        with self.lock:
            if draft_id in self.sending:
                raise RequestError(HTTPStatus.CONFLICT, "invalid_draft")
            return store.resolve_delivery(
                draft_id, int(message_id), revision=_field(data, "revision")
            )

    def mutate(self, path, query, data):
        if path == "/api/language":
            _fields(data, {"language"})
            language = _field(data, "language")
            with self.lock, Store(self.path) as primary:
                try:
                    primary.set_language(language)
                except ValueError as error:
                    raise RequestError(
                        HTTPStatus.BAD_REQUEST, "invalid_request"
                    ) from error
                self.language = language
            return HTTPStatus.OK, {"language": language}
        match = DRAFT_PATH.fullmatch(path)
        if (
            path not in {"/api/settings", "/api/generate", "/api/drafts", "/api/import"}
            and not match
        ):
            raise RequestError(HTTPStatus.NOT_FOUND, "not_found")
        action = match[2] if match else None
        with self.queue(query) as (store, demo):
            if demo and path != "/api/drafts" and action != "review":
                raise RequestError(HTTPStatus.FORBIDDEN, "demo_only")
            if path == "/api/settings":
                with self.lock:
                    self.settings = self.settings.updated(data)
                    result = self.settings
                return HTTPStatus.OK, {"settings": result.public()}
            if path == "/api/generate":
                return HTTPStatus.OK, {"body": self.generate(data)}
            if path == "/api/import":
                _fields(data, {"text"})
                snapshot = _field(data, "text")
                try:
                    result = intake.import_snapshot(store, snapshot)
                except (ValueError, RecursionError) as error:
                    raise RequestError(
                        HTTPStatus.BAD_REQUEST, "invalid_snapshot"
                    ) from error
                return HTTPStatus.OK, result
            if path == "/api/drafts":
                _fields(data, {"title", "source_url", "body"})
                draft, created = store.add_with_result(
                    _field(data, "title"),
                    _field(data, "source_url"),
                    _field(data, "body"),
                )
                return HTTPStatus.CREATED, {
                    "draft": _panel_draft(draft, demo=demo),
                    "duplicate": not created,
                }
            draft_id = int(match[1])
            if action == "review":
                _fields(data, {"action"}, {"body", "revision", "sample_title"})
                request = _field(data, "action")
                if request not in {"approve", "return", "save"}:
                    raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request")
                body = _field(data, "body") if data.get("body") is not None else None
                revision = _field(data, "revision") if "revision" in data else None
            try:
                store.get(draft_id)
            except ValueError as error:
                raise RequestError(HTTPStatus.NOT_FOUND, "not_found") from error
            if action == "review":
                title = _field(data, "sample_title") if "sample_title" in data else None
                draft = store.review(
                    draft_id, request, body, revision=revision, sample_title=title
                )
            elif action == "send":
                draft = self.send(store, draft_id, data)
            else:
                draft = self.resolve(store, draft_id, data)
            return HTTPStatus.OK, {"draft": _panel_draft(draft)}


def _panel_draft(draft, *, demo=False):
    if demo and (sample := pristine_sample(draft)):
        draft["sample"] = sample
    draft["revision"] = review_revision(draft)
    del draft["version"]
    for name in ("id", "message_id"):
        value = draft[name]
        if value is not None and value >= 2**53:
            draft[name] = str(value)
    return draft


class PanelServer(ThreadingHTTPServer):
    daemon_threads = False  # Finish in-flight deliveries on an orderly exit.

    def __init__(self, port, handler):
        self.access_token = secrets.token_urlsafe(32)
        super().__init__(("127.0.0.1", port), handler)


def make_server(database: Path, port: int = 0, *, allow_exit=False) -> PanelServer:
    """Create the local panel server. The caller owns its lifecycle."""
    workspace = Workspace(Path(database))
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

        def _read_json(self, limit):
            if self.headers.get_all("Transfer-Encoding"):
                raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request")
            types = self.headers.get_all("Content-Type") or []
            if len(types) != 1 or self.headers.get_content_type() != "application/json":
                raise RequestError(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, "invalid_request")
            lengths = self.headers.get_all("Content-Length") or []
            if len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,10}", lengths[0]):
                raise RequestError(HTTPStatus.BAD_REQUEST, "invalid_request")
            length = int(lengths[0])
            if length > limit:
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
                path, _, query = self.path.partition("?")
                if path in STATIC_FILES:
                    filename, content_type = STATIC_FILES[path]
                    data = files(__package__).joinpath("static", filename).read_bytes()
                    self._send(HTTPStatus.OK, data, content_type)
                elif path == "/api/drafts":
                    self._check_token("X-Panel-Token", self.server.access_token)
                    with workspace.queue(query) as (store, demo):
                        drafts = [_panel_draft(d, demo=demo) for d in store.list_drafts()]
                    settings = Settings(revision="") if demo else workspace.settings
                    self._json(
                        HTTPStatus.OK,
                        {
                            "drafts": drafts,
                            "token": csrf_token,
                            "settings": settings.public(demo=demo),
                            "queue": "demo" if demo else "work",
                            "can_switch": not workspace.demo_only,
                            "can_exit": allow_exit,
                            "language": workspace.language,
                        },
                    )
                else:
                    raise RequestError(HTTPStatus.NOT_FOUND, "not_found")
            except RequestError as error:
                self._json(error.status, {"error": error.code})
            except ConnectionError:
                return
            except (sqlite3.Error, OSError):
                self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "storage_error"})

        def do_POST(self):
            try:
                host = self._check_host()
                self._check_mutation(host)
                path, _, query = self.path.partition("?")
                limit = MAX_IMPORT_BYTES if path == "/api/import" else MAX_BODY_BYTES
                data = self._read_json(limit)
                if path == "/api/exit" and allow_exit:
                    _fields(data, set())
                    try:
                        self._json(HTTPStatus.OK, {})
                    finally:
                        self.server.shutdown()
                    return
                status, result = workspace.mutate(path, query, data)
                self._json(status, result)
            except RequestError as error:
                self._json(error.status, {"error": error.code})
            except ReviewConflict:
                self._json(HTTPStatus.CONFLICT, {"error": "invalid_draft"})
            except delivery.InvalidMessage:
                self._json(HTTPStatus.BAD_REQUEST, {"error": "invalid_message"})
            except ValueError:
                self._json(HTTPStatus.BAD_REQUEST, {"error": "invalid_draft"})
            except ConnectionError:
                return
            except (sqlite3.Error, OSError):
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
