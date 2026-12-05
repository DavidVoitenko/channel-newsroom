"""Send one reviewed plain-text post through the official Telegram Bot API."""

from __future__ import annotations

import http.client
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

from .store import Store, review_revision

_TOKEN = re.compile(r"[0-9]{6,20}:[A-Za-z0-9_-]{20,100}")
_CHAT = re.compile(r"(?:@[A-Za-z][A-Za-z0-9_]{4,31}|-[1-9][0-9]{0,18})")
_MAX_RESPONSE_BYTES = 64_000
_REJECTION_CODES = {400, 401, 403, 404, 429}


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def validate_chat_id(chat: str) -> str:
    if not _CHAT.fullmatch(chat):
        raise ValueError("use a Telegram @channel name or a negative numeric chat ID")
    if chat.startswith("-") and int(chat) <= -(2**52):
        raise ValueError("numeric chat ID exceeds Telegram's range")
    return chat


def validate_token(token: str) -> None:
    if not _TOKEN.fullmatch(token):
        raise ValueError("set TELEGRAM_BOT_TOKEN to the token of your Telegram bot")


class InvalidMessage(ValueError):
    pass


def validate_message(body: str) -> None:
    if not body.strip() or len(body) > 4_096:
        raise InvalidMessage("Telegram text must contain 1 to 4,096 characters")
    body.encode("utf-8")


def _valid_destination(chat: object, requested: str) -> bool:
    if not isinstance(chat, dict):
        return False
    chat_id = chat.get("id")
    if type(chat_id) is not int or not -(2**52) < chat_id < 0:
        return False
    # A channel may have several usernames, the receipt gives its primary one.
    return requested.startswith("@") or str(chat_id) == requested


def _read_response(
    response: object, http_status: int, chat: str
) -> tuple[str, int | None]:
    raw = response.read(_MAX_RESPONSE_BYTES + 1)
    # HTTPResponse.read(n) can return short data at EOF without raising.
    remaining = getattr(response, "length", None)
    if len(raw) > _MAX_RESPONSE_BYTES or remaining:
        return "uncertain", None
    try:
        payload = json.loads(raw)
    except (ValueError, RecursionError):
        return "uncertain", None
    if not isinstance(payload, dict):
        return "uncertain", None
    if http_status in _REJECTION_CODES and payload.get("ok") is False:
        code = payload.get("error_code")
        if type(code) is int and code == http_status:
            return "rejected", None
    result = payload.get("result")
    if http_status == 200 and payload.get("ok") is True and isinstance(result, dict):
        message_id = result.get("message_id")
        if (
            type(message_id) is int
            and 0 < message_id < 2**63
            and _valid_destination(result.get("chat"), chat)
        ):
            return "sent", message_id
    return "uncertain", None


def send_message(token: str, chat: str, body: str) -> tuple[str, int | None]:
    validate_token(token)
    validate_chat_id(chat)
    validate_message(body)
    payload = {
        "chat_id": chat,
        "text": body,
        "link_preview_options": {"is_disabled": True},
    }
    req = Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=json.dumps(payload, ensure_ascii=False).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    opener = build_opener(ProxyHandler({}), _NoRedirect())
    try:
        try:
            with opener.open(req, timeout=15) as response:
                return _read_response(response, response.status, chat)
        except HTTPError as exc:
            with exc:
                return _read_response(exc, exc.code, chat)
    except (URLError, OSError, ValueError, http.client.HTTPException):
        return "uncertain", None


def begin_delivery(
    store: Store,
    draft_id: int,
    token: str,
    destination: str,
    *,
    revision: str | None = None,
) -> dict:
    if store.is_demo():
        raise ValueError("synthetic demo drafts cannot be sent")
    validate_token(token)
    validate_chat_id(destination)
    draft = store.get(draft_id)
    validate_message(draft["body"])
    if revision is None:
        revision = review_revision(draft)
    return store.claim_delivery(draft_id, destination, revision=revision)


def complete_delivery(store: Store, draft: dict, token: str) -> dict:
    """Send the immutable text and destination from a committed delivery claim."""
    try:
        status, message_id = send_message(token, draft["destination"], draft["body"])
    except Exception:
        # Once the transport starts, a failure cannot prove non-delivery.
        status, message_id = "uncertain", None
    return store.finish_delivery(draft["id"], status, message_id)
