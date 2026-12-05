"""Read small, local feed snapshots or JSON. Source URLs are never fetched."""

from __future__ import annotations

import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree as ET

from .store import Store

_MAX_SIZE = 1_000_000
_MAX_ITEMS = 100
_ATOM = "{http://www.w3.org/2005/Atom}"
_XML_BASE = "{http://www.w3.org/XML/1998/namespace}base"


class _PlainText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.hidden = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style"}:
            self.hidden += 1
        elif not self.hidden and tag in {"br", "p", "li", "div"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self.hidden:
            self.hidden -= 1
        elif not self.hidden and tag in {"p", "li", "div"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            self.parts.append(data)


def _plain(value: str) -> str:
    html = _PlainText()
    html.feed(value)
    html.close()
    return "\n".join(
        line.strip() for line in "".join(html.parts).splitlines() if line.strip()
    )


def _validated_json(text: str) -> list[tuple[str, str, str]]:
    data = json.loads(text)
    if not isinstance(data, list) or not 1 <= len(data) <= _MAX_ITEMS:
        raise ValueError("expected a JSON array with 1 to 100 draft objects")
    result = []
    for item in data:
        if not isinstance(item, dict) or set(item) - {"title", "source_url", "body"}:
            raise ValueError("JSON drafts accept title, body and optional source_url")
        values = (item.get("title"), item.get("source_url", ""), item.get("body"))
        if not all(isinstance(value, str) for value in values):
            raise ValueError("title, body and source_url must be strings")
        result.append(values)
    return result


def _atom_text(element: ET.Element | None) -> str:
    if element is None:
        return ""
    kind = element.get("type", "text").partition(";")[0].strip().lower()
    if kind in {"xhtml", "application/xhtml+xml"}:
        for child in element.iter():
            child.tag = child.tag.rsplit("}", 1)[-1]
        element.tag = "div"
        return _plain(ET.tostring(element, encoding="unicode", method="html"))
    initial = element.text or ""
    if kind in {"html", "text/html"}:
        return _plain(initial)
    if kind == "text" or kind.startswith("text/"):
        return initial.strip()
    return ""


def _atom_url(root: ET.Element, entry: ET.Element) -> str:
    for link in entry.findall(_ATOM + "link"):
        if link.get("rel", "alternate") == "alternate":
            href = link.get("href", "").strip()
            base = ""
            try:
                for node in (root, entry, link):
                    base = urljoin(base, node.get(_XML_BASE, ""))
                return urljoin(base, href)
            except ValueError:
                # Keep per-item URL validation in the store.
                return href
    return ""


def _feed(text: str) -> list[tuple[str, str, str]]:
    upper = text.upper()
    if "<!DOCTYPE" in upper or "<!ENTITY" in upper:
        raise ValueError("XML feeds must not contain a DTD or entity declarations")
    root = ET.fromstring(text)
    if root.tag == "rss" and root.get("version") == "2.0":
        result = []
        for item in root.findall("./channel/item")[: _MAX_ITEMS + 1]:
            title = _plain(item.findtext("title", ""))
            body = _plain(item.findtext("description", ""))
            if body and not title:
                title = body.partition("\n")[0][:300]
            result.append((title, item.findtext("link", "").strip(), body))
    elif root.tag == _ATOM + "feed":
        result = []
        for entry in root.findall(_ATOM + "entry")[: _MAX_ITEMS + 1]:
            url = _atom_url(root, entry)
            title = _atom_text(entry.find(_ATOM + "title"))
            body = _atom_text(entry.find(_ATOM + "summary")) or _atom_text(
                entry.find(_ATOM + "content")
            )
            result.append((title, url.strip(), body))
    else:
        raise ValueError("expected RSS 2.0 or Atom 1.0")
    if not 1 <= len(result) <= _MAX_ITEMS:
        raise ValueError("expected 1 to 100 feed entries")
    return [(title, url, body or title) for title, url, body in result]


def read_drafts(path: Path) -> list[tuple[str, str, str]]:
    with path.open("rb") as source:
        raw = source.read(_MAX_SIZE + 1)
    if len(raw) > _MAX_SIZE:
        raise ValueError("input file must be at most 1 MB")
    return _parse(raw.decode("utf-8"))


def _parse(text: str) -> list[tuple[str, str, str]]:
    text = text.removeprefix("\ufeff")
    if text.lstrip().startswith("<"):
        try:
            return _feed(text)
        except ET.ParseError as exc:
            raise ValueError("invalid XML feed") from exc
    return _validated_json(text)


def import_snapshot(store: Store, text: str) -> dict[str, int]:
    """Import a UTF-8 snapshot with the same limits and rules as CLI intake."""
    if len(text.encode("utf-8")) > _MAX_SIZE:
        raise ValueError("input file must be at most 1 MB")
    try:
        entries = _parse(text)
    except (RecursionError, AssertionError) as error:
        raise ValueError("invalid snapshot") from error

    counts = dict(added=0, duplicates=0, skipped=0)
    for entry in entries:
        try:
            _, added = store.add_with_result(*entry)
        except ValueError:
            counts["skipped"] += 1
        else:
            counts["added" if added else "duplicates"] += 1
    return counts
