"""Command line for importing, reviewing and publishing text with a local queue."""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
import webbrowser
from importlib.resources import files
from pathlib import Path

from . import __version__
from .delivery import send_message, validate_chat_id, validate_message, validate_token
from .intake import read_drafts
from .store import Store

_LANGUAGES = (
    "en",
    "ru",
    "uk",
    "es",
    "pt",
    "de",
    "fr",
    "it",
    "pl",
    "nl",
    "sv",
    "tr",
    "hi",
    "fil",
    "id",
)
_DEMO = (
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


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="channel-newsroom",
        description="Review and publish text from a local editorial queue.",
    )
    parser.add_argument(
        "--data-dir", type=Path, default=Path(".newsroom"), help="local data directory"
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name, description in (
        ("serve", "open the local review panel"),
        ("demo", "open a separate sample queue"),
    ):
        command = commands.add_parser(name, help=description)
        command.add_argument("--port", type=int, default=8788)
        command.add_argument(
            "--open", action="store_true", help="open in your default browser"
        )
        command.add_argument(
            "--print-link", action="store_true", help="print the private panel link"
        )
    ingest = commands.add_parser(
        "ingest", help="add drafts from a local JSON, RSS or Atom file"
    )
    ingest.add_argument("file", type=Path)
    commands.add_parser("list", help="list the current drafts as JSON")
    guide = commands.add_parser("guide", help="read a localized quick start")
    guide.add_argument("language", choices=_LANGUAGES)
    resolve = commands.add_parser(
        "resolve", help="record a message ID you have manually verified"
    )
    resolve.add_argument("id", type=int)
    resolve.add_argument("--message-id", type=int, required=True)
    for name, description in (
        ("approve", "approve a draft"),
        ("return", "return a draft for edits"),
        ("preview", "show the approved Telegram text"),
        ("send", "send one approved draft"),
    ):
        command = commands.add_parser(name, help=description)
        command.add_argument("id", type=int)
        if name == "send":
            command.add_argument(
                "--chat-id", required=True, help="@channel or negative chat ID"
            )
    return parser


def _json(value: object) -> None:
    # JSON stays readable and portable even when redirected to a legacy console.
    print(json.dumps(value, ensure_ascii=True, indent=2))


def _serve(database: Path, port: int, open_browser: bool, print_link: bool) -> None:
    from .panel import make_server

    with make_server(database, port=port) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        link = f"{url}#access={server.access_token}"
        print(link if print_link else url, flush=True)
        if open_browser:
            try:
                opened = webbrowser.open(link)
            except Exception:
                # Browser launch errors may include the private link.
                opened = False
            if not opened and not print_link:
                raise ValueError("browser launch failed. Rerun with --print-link")
        elif not print_link:
            print(
                "For panel access, restart with --open or --print-link.",
                file=sys.stderr,
            )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def _send(store: Store, draft_id: int, destination: str) -> int:
    if store.is_demo():
        raise ValueError("synthetic demo drafts cannot be sent")
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    validate_token(token)
    validate_chat_id(destination)
    validate_message(store.get(draft_id)["body"])
    draft = store.claim_delivery(draft_id, destination)
    try:
        validate_message(draft["body"])
    except ValueError:
        store.finish_delivery(draft_id, "rejected")
        raise
    try:
        status, message_id = send_message(token, destination, draft["body"])
    except Exception:
        # Once the transport starts, an unexpected failure does not prove non-delivery.
        status, message_id = "uncertain", None
    receipt = store.finish_delivery(draft_id, status, message_id)
    _json({key: receipt[key] for key in ("id", "status", "destination", "message_id")})
    if status == "uncertain":
        print(
            "Check Telegram for this publication before acting on it.", file=sys.stderr
        )
    return 0 if status == "sent" else 1


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "guide":
            guide = files("channel_newsroom.guides").joinpath(f"{args.language}.txt")
            text = guide.read_text(encoding="utf-8")
            buffer = getattr(sys.stdout, "buffer", None)
            if buffer is not None and not sys.stdout.isatty():
                buffer.write(text.encode("utf-8"))
                buffer.flush()
            else:
                print(text, end="")
            return 0
        directory = args.data_dir / "demo" if args.command == "demo" else args.data_dir
        if args.command == "send" and not (directory / "newsroom.sqlite3").is_file():
            raise ValueError("create a local queue and approve a draft first")
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        database = directory / "newsroom.sqlite3"
        legacy_demo = (directory / ".synthetic-demo").is_file()
        if args.command in {"serve", "demo"}:
            if not 0 <= args.port <= 65535:
                raise ValueError("port must be 0 to 65535")
            with Store(database) as store:
                if legacy_demo:
                    store.mark_demo()
                if args.command == "demo":
                    store.mark_demo(require_empty=True)
                    for entry in _DEMO:
                        store.add(*entry)
            _serve(database, args.port, args.open, args.print_link)
            return 0

        with Store(database) as store:
            if legacy_demo:
                store.mark_demo()
            if args.command == "list":
                _json(store.list_drafts())
            elif args.command == "ingest":
                accepted = []
                errors = []
                for index, entry in enumerate(read_drafts(args.file), 1):
                    try:
                        accepted.append(store.add(*entry)["id"])
                    except ValueError as exc:
                        errors.append({"item": index, "error": str(exc)})
                _json({"draft_ids": accepted, "errors": errors})
                return 1 if errors else 0
            elif args.command in {"approve", "return"}:
                _json(store.review(args.id, args.command))
            elif args.command == "preview":
                draft = store.get(args.id)
                if draft["status"] != "approved":
                    raise ValueError(
                        "approve the draft before previewing it for delivery"
                    )
                validate_message(draft["body"])
                _json({"id": draft["id"], "text": draft["body"]})
            elif args.command == "send":
                return _send(store, args.id, args.chat_id)
            elif args.command == "resolve":
                _json(store.resolve_delivery(args.id, args.message_id))
        return 0
    except (OSError, sqlite3.Error, ValueError, RecursionError) as exc:
        message = str(exc).encode("ascii", errors="backslashreplace").decode("ascii")
        print(f"channel-newsroom: {message}", file=sys.stderr)
        return 1
