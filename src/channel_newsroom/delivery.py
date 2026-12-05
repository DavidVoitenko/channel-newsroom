"""Send one reviewed plain-text post through the official Telegram Bot API."""

from __future__ import annotations

import http.client
import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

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
    return chat


def validate_token(token: str) -> None:
    if not _TOKEN.fullmatch(token):
        raise ValueError("set TELEGRAM_BOT_TOKEN to the token of your Telegram bot")


def validate_message(body: str) -> None:
    if not body.strip() or len(body.encode("utf-16-le")) // 2 > 4_096:
        raise ValueError("Telegram text must contain 1 to 4,096 UTF-16 code units")


def _read_response(response: object, http_status: int) -> tuple[str, int | None]:
    raw = response.read(_MAX_RESPONSE_BYTES + 1)
    if len(raw) > _MAX_RESPONSE_BYTES:
        return "uncertain", None
    try:
        payload = json.loads(raw)
    except (ValueError, RecursionError):
        return "uncertain", None
    if not isinstance(payload, dict):
        return "uncertain", None
    if http_status in _REJECTION_CODES and payload.get("ok") is False:
        if payload.get("error_code") == http_status:
            return "rejected", None
    result = payload.get("result")
    if http_status == 200 and payload.get("ok") is True and isinstance(result, dict):
        message_id = result.get("message_id")
        if type(message_id) is int and 0 < message_id < 2**63:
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
                return _read_response(response, response.status)
        except HTTPError as exc:
            with exc:
                return _read_response(exc, exc.code)
    except (URLError, OSError, ValueError, http.client.HTTPException):
        return "uncertain", None
