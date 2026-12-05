"""Persist reviewed drafts and delivery states in SQLite."""

import hashlib
import json
import os
import sqlite3
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

from .guides import LANGUAGES

_DRAFT_COLUMNS = (
    "id, title, source_url, body, status, created_at, destination, message_id, version"
)
_TITLE_LIMIT = 300
_BODY_LIMIT = 20_000
_SOURCE_URL_LIMIT = 2048
_SCHEMA = """
CREATE TABLE IF NOT EXISTS drafts (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    source_url TEXT NOT NULL,
    body TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft' CHECK (
        status IN ('draft', 'returned', 'approved', 'sending', 'sent', 'uncertain', 'rejected')
    ),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    destination TEXT,
    message_id INTEGER,
    version INTEGER NOT NULL DEFAULT 0,
    source_key TEXT NOT NULL,
    content_key TEXT NOT NULL,
    UNIQUE (source_key, content_key)
);
CREATE TABLE IF NOT EXISTS metadata (
    key TEXT PRIMARY KEY
);
"""
_IS_DEMO = "EXISTS (SELECT 1 FROM metadata WHERE key = 'demo')"
_SAMPLES = (
    (
        "A library will open on Saturdays",
        "https://example.org/library",
        "The fictional Maple Library will open on Saturdays starting next month.",
    ),
    (
        "A trial bus route adds two stops",
        "https://example.org/transit",
        "The fictional town will try two extra stops for three weeks. The timetable is still a draft.",
    ),
)


def pristine_sample(draft: dict) -> str | None:
    """Identify untouched sample content within a known demo queue."""
    if draft["status"] != "draft" or draft["version"] != 0:
        return None
    fields = (draft["title"], draft["source_url"], draft["body"])
    if fields == _SAMPLES[0]:
        return "previewLibrary"
    if fields == _SAMPLES[1]:
        return "previewBus"
    return None


def _required_text(value: str, field: str, limit: int | None = None) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a non-empty string")
    if limit is not None and len(value) > limit:
        raise ValueError(f"{field} must be at most {limit} characters")
    value = value.strip()
    if not value:
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _validate_id(value: object, field: str) -> None:
    if type(value) is not int or not 1 <= value < 2**63:
        raise ValueError(f"{field} must be a positive integer in SQLite's range")


def _source_key(url: str) -> str:
    if not url:
        return ""
    error = "source URL must be an absolute HTTP or HTTPS URL"
    if "\\" in url:
        raise ValueError("source URL cannot contain a backslash")
    if any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in url):
        raise ValueError(error)
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError as exc:
        raise ValueError(error) from exc
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError(error)
    if "@" in parts.netloc:
        raise ValueError("source URL cannot contain user information")

    host = parts.hostname.lower()
    if ":" in host:
        host = f"[{host}]"
    default_port = 80 if parts.scheme == "http" else 443
    if port is not None and port != default_port:
        host = f"{host}:{port}"
    return parts._replace(netloc=host, path=parts.path or "/").geturl()


def _content_key(title: str, body: str) -> str:
    values = [
        " ".join(unicodedata.normalize("NFC", value).split()) for value in (title, body)
    ]
    return hashlib.sha256(json.dumps(values).encode("ascii")).hexdigest()


def review_revision(draft: dict) -> str:
    # The version changes even when an editor approves identical text again.
    values = (
        draft["id"],
        draft["created_at"],
        draft["version"],
        draft["status"],
        draft["body"],
        draft["destination"],
    )
    return hashlib.sha256(json.dumps(values).encode("ascii")).hexdigest()


class ReviewConflict(ValueError):
    """The editor has an older copy of this draft."""


class Store:
    """Store drafts in a local database; use one connection per worker."""

    def __init__(self, path: Path):
        if os.fspath(path) != ":memory:":
            try:
                # Create with private permissions before SQLite opens the file.
                # O_EXCL leaves an existing database untouched during concurrent startup.
                descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            except FileExistsError:
                pass
            except OSError as exc:
                raise sqlite3.OperationalError(
                    "unable to create database file"
                ) from exc
            else:
                os.close(descriptor)
        self._db = sqlite3.connect(path)
        self._db.row_factory = sqlite3.Row
        try:
            self._db.executescript(_SCHEMA)
            self._ensure_version()
        except sqlite3.Error:
            self._db.close()
            raise

    def _ensure_version(self):
        def has_version():
            columns = self._db.execute("PRAGMA table_info(drafts)")
            return any(row["name"] == "version" for row in columns)

        if not has_version():
            with self._db:
                self._db.execute("BEGIN IMMEDIATE")
                if not has_version():
                    self._db.execute(
                        "ALTER TABLE drafts ADD COLUMN version INTEGER NOT NULL DEFAULT 0"
                    )

    def __enter__(self) -> "Store":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self._db.close()

    def mark_demo(self, *, require_empty: bool = False) -> None:
        """Permanently mark a synthetic queue as ineligible for delivery."""
        with self._db:
            if require_empty:
                self._db.execute("BEGIN IMMEDIATE")
                if (
                    not self.is_demo()
                    and self._db.execute("SELECT 1 FROM drafts LIMIT 1").fetchone()
                ):
                    raise ValueError(
                        "demo path contains a working queue, choose another --data-dir"
                    )
            self._db.execute("INSERT OR IGNORE INTO metadata (key) VALUES ('demo')")

    def is_demo(self) -> bool:
        return bool(self._db.execute(f"SELECT {_IS_DEMO}").fetchone()[0])

    def language(self) -> str | None:
        row = self._db.execute(
            "SELECT key FROM metadata WHERE key GLOB 'language=*'"
        ).fetchone()
        value = row["key"].removeprefix("language=") if row else None
        return value if value in LANGUAGES else None

    def set_language(self, value: str) -> None:
        if value not in LANGUAGES:
            raise ValueError("unsupported language")
        with self._db:
            self._db.execute("DELETE FROM metadata WHERE key GLOB 'language=*'")
            self._db.execute(
                "INSERT INTO metadata (key) VALUES (?)", (f"language={value}",)
            )

    def seed_demo(self) -> None:
        self.mark_demo(require_empty=True)
        for entry in _SAMPLES:
            self.add(*entry)

    def add(self, title: str, source_url: str, body: str) -> dict:
        """Return the original entry on duplicate intake, including after a review edit.

        A change in the normalized title or body creates a separate draft for the source.
        Text comparison folds whitespace and normalizes Unicode while preserving case.
        Source comparison folds the scheme and host, default port, and empty path.
        """
        return self.add_with_result(title, source_url, body)[0]

    def add_with_result(
        self, title: str, source_url: str, body: str
    ) -> tuple[dict, bool]:
        """Return the stored draft and whether this operation created it."""
        title = _required_text(title, "title", _TITLE_LIMIT)
        body = _required_text(body, "body", _BODY_LIMIT)
        if not isinstance(source_url, str):
            raise ValueError("source URL must be a string")
        if len(source_url) > _SOURCE_URL_LIMIT:
            raise ValueError(
                f"source URL must be at most {_SOURCE_URL_LIMIT} characters"
            )
        source_url = source_url.strip()
        source_key = _source_key(source_url)
        content_key = _content_key(title, body)
        with self._db:
            insert = self._db.execute(
                """
                INSERT INTO drafts (title, source_url, body, source_key, content_key)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT (source_key, content_key) DO NOTHING
                """,
                (title, source_url, body, source_key, content_key),
            )
            row = self._db.execute(
                f"SELECT {_DRAFT_COLUMNS} FROM drafts WHERE source_key = ? AND content_key = ?",
                (source_key, content_key),
            ).fetchone()
        return dict(row), insert.rowcount == 1

    def get(self, draft_id: int) -> dict:
        _validate_id(draft_id, "Draft ID")
        row = self._db.execute(
            f"SELECT {_DRAFT_COLUMNS} FROM drafts WHERE id = ?", (draft_id,)
        ).fetchone()
        if row is None:
            raise ValueError(f"Draft {draft_id} does not exist")
        return dict(row)

    def list_drafts(self) -> list[dict]:
        rows = self._db.execute(f"SELECT {_DRAFT_COLUMNS} FROM drafts ORDER BY id DESC")
        return [dict(row) for row in rows]

    def review(
        self,
        draft_id: int,
        action: str,
        body: str | None = None,
        *,
        revision: str | None = None,
        sample_title: str | None = None,
    ) -> dict:
        if body is not None:
            body = _required_text(body, "body", _BODY_LIMIT)
        if action == "approve":
            updates = "status = 'approved', body = COALESCE(?, body)"
            allowed = "'draft', 'returned'"
        elif action == "save" and body is not None:
            updates = "body = ?"
            allowed = "'draft', 'returned'"
        elif action == "return":
            updates = (
                "status = 'returned', body = COALESCE(?, body), destination = NULL"
            )
            allowed = "'draft', 'returned', 'approved', 'rejected'"
        else:
            raise ValueError("Review action must be approve, return or save with text")
        args = (body,)
        if sample_title is not None:
            if not self.is_demo() or body is None or revision is None:
                raise ValueError("Only a complete demo sample can be localized")
            sample = self.get(draft_id)
            if review_revision(sample) != revision:
                raise ReviewConflict("Draft has changed. Reload before reviewing.")
            if not pristine_sample(sample):
                raise ValueError("Only an untouched demo sample can be localized")
            updates += ", title = ?"
            args += (_required_text(sample_title, "title", _TITLE_LIMIT),)
        return self._transition(draft_id, action, updates, args, allowed, revision=revision)

    def claim_delivery(
        self, draft_id: int, destination: str, *, revision: str | None = None
    ) -> dict:
        destination = _required_text(destination, "destination")
        return self._transition(
            draft_id,
            "claim delivery for",
            "status = 'sending', destination = ?",
            (destination,),
            "'approved'",
            block_demo=True,
            revision=revision,
        )

    def finish_delivery(
        self, draft_id: int, delivery_status: str, message_id: int | None = None
    ) -> dict:
        if delivery_status not in {"sent", "uncertain", "rejected"}:
            raise ValueError("Delivery status must be sent, uncertain, or rejected")
        if delivery_status == "sent":
            _validate_id(message_id, "Message ID")
        elif message_id is not None:
            raise ValueError("Only sent delivery can record a message ID")
        return self._transition(
            draft_id,
            "finish delivery for",
            "status = ?, message_id = ?",
            (delivery_status, message_id),
            "'sending'",
        )

    def resolve_delivery(
        self, draft_id: int, message_id: int, *, revision: str | None = None
    ) -> dict:
        """Record an operator-confirmed message ID for an incomplete delivery."""
        _validate_id(message_id, "Message ID")
        return self._transition(
            draft_id,
            "resolve delivery for",
            "status = 'sent', message_id = ?",
            (message_id,),
            "'sending', 'uncertain'",
            revision=revision,
        )

    def _transition(
        self,
        draft_id: int,
        action: str,
        updates: str,
        values: tuple,
        allowed: str,
        *,
        block_demo: bool = False,
        revision: str | None = None,
    ) -> dict:
        _validate_id(draft_id, "Draft ID")
        demo_guard = f"AND NOT {_IS_DEMO}" if block_demo else ""
        with self._db:
            if revision is not None:
                self._db.execute("BEGIN IMMEDIATE")
                if review_revision(self.get(draft_id)) != revision:
                    raise ReviewConflict("Draft has changed. Reload before reviewing.")
            result = self._db.execute(
                f"UPDATE drafts SET {updates}, version = version + 1 "
                f"WHERE id = ? AND status IN ({allowed}) {demo_guard}",
                (*values, draft_id),
            )
            if result.rowcount != 1 and block_demo and self.is_demo():
                raise ValueError("Demo databases cannot claim external delivery")
            draft = self.get(draft_id)
            if result.rowcount != 1:
                raise ValueError(
                    f"Cannot {action} draft {draft_id} in status {draft['status']}"
                )
        return draft
