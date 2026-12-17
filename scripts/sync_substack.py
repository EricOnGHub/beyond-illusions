#!/usr/bin/env python3
"""Synchronize public Substack RSS headlines to a safe static JSON feed.

Uses only the Python standard library. No authentication or user secrets.
Only public RSS metadata/excerpts are stored; paywalled full text is never copied.
"""
from __future__ import annotations

import datetime as dt
import hashlib
from email.utils import parsedate_to_datetime
from urllib.error import HTTPError
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlparse
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "site.json"
OUT = ROOT / "data" / "substack.json"
NS = {"media": "http://search.yahoo.com/mrss/", "content": "http://purl.org/rss/1.0/modules/content/"}


class TextOnly(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.chunks = []

    def handle_data(self, data):
        self.chunks.append(data)

    def text(self):
        return " ".join(" ".join(self.chunks).split())


def clean(value: str, limit: int = 350) -> str:
    parser = TextOnly()
    parser.feed(html.unescape(value or ""))
    return parser.text()[:limit]


def safe_http(url: str) -> str:
    try:
        parsed = urlparse((url or "").strip())
        if parsed.scheme in ("https", "http") and parsed.netloc:
            return parsed.geturl()
    except ValueError:
        pass
    return ""


def pick_image(item: ET.Element) -> str:
    enclosure = item.find("enclosure")
    if enclosure is not None and (enclosure.get("type") or "").startswith("image/"):
        image = safe_http(enclosure.get("url", ""))
        if image:
            return image
    thumbnail = item.find("media:thumbnail", NS)
    if thumbnail is not None:
        image = safe_http(thumbnail.get("url", ""))
        if image:
            return image
    for field in ("description", "{http://purl.org/rss/1.0/modules/content/}encoded"):
        body = item.findtext(field) or ""
        match = re.search(r'<img[^>]+src=["\']([^"\']+)', html.unescape(body), flags=re.I)
        if match:
            image = safe_http(html.unescape(match.group(1)))
            if image:
                return image
    return ""


def classify(title, excerpt):
    groups = {
        "Economics": "inflation interest rates gdp recession productivity monetary fiscal unemployment tariffs trade",
        "Geopolitics": "geopolitics sanctions diplomacy military security conflict sovereignty nato",
        "Capital Flows": "capital flows investment private equity venture capital sovereign wealth acquisition funding",
        "Industries": "industry manufacturing semiconductor technology energy logistics artificial intelligence",
        "Law & Policy": "law legal regulation legislation court statute treaty compliance policy",
    }
    text = (title + " " + excerpt).lower()
    scores = {k: sum(len(re.findall(r"\b" + re.escape(w) + r"\b", text)) for w in words.split()) for k, words in groups.items()}
    return max(scores, key=scores.get) if max(scores.values()) else "Analysis"


def main() -> int:
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    publication = (config.get("substackUrl") or "").strip().rstrip("/")
    parsed = urlparse(publication)
    if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
        print("No valid HTTPS Substack URL configured; keeping existing feed unchanged.")
        return 0
    if not (parsed.hostname or "").endswith(".substack.com") and parsed.hostname not in ("substack.com",):
        print("Using a custom publication domain:", parsed.hostname)
    feed_url = publication + "/feed"
    req = Request(feed_url, headers={"User-Agent": "BeyondIllusionsPublication/1.0", "Accept": "application/rss+xml, application/xml"})
    try:
        with urlopen(req, timeout=25) as resp:
            xml = resp.read(8_000_000)
    except HTTPError as exc:
        if exc.code == 403:
            raise RuntimeError("Substack denied RSS access (403). Confirm publication URL or use an authorized public export; existing archive preserved.") from exc
        raise
    root = ET.fromstring(xml)
    channel = root.find("channel")
    if channel is None:
        raise RuntimeError("No RSS channel element in Substack response.")
    entries = []
    for item in channel.findall("item")[:80]:
        url = safe_http(item.findtext("link") or "")
        title = clean(item.findtext("title") or "", 250)
        if not title or not url:
            continue
        excerpt = clean(item.findtext("description") or "", 350)
        categories = [clean(c.text or "", 100) for c in item.findall("category")]
        normalized = {"world": "World", "economics": "Economics", "markets": "Markets", "industries": "Industries", "capital flows": "Capital Flows", "geopolitics": "Geopolitics", "law & policy": "Law & Policy"}
        category = next((normalized[c.lower()] for c in categories if c.lower() in normalized), classify(title, excerpt))
        entries.append({
            "title": title,
            "link": url,
            "guid": (item.findtext("guid") or url)[:600],
            "date": clean(item.findtext("pubDate") or "", 80),
            "description": excerpt,
            "category": category,
            "image": pick_image(item)
        })
    # Preserve historical metadata beyond the rolling RSS window.
    previous = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else []
    merged = {p["link"]: p for p in previous if p.get("link")}
    for p in entries:
        merged[p["link"]] = p
    def date_key(p):
        try:
            return parsedate_to_datetime(p["date"]).timestamp()
        except (ValueError, TypeError, KeyError):
            return 0
    entries = sorted(merged.values(), key=date_key, reverse=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(entries, ensure_ascii=False, indent=2) + "\n"
    if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
        OUT.write_text(text, encoding="utf-8")
        print(f"Updated {OUT.relative_to(ROOT)} with {len(entries)} articles")
    else:
        print(f"Feed unchanged ({len(entries)} articles)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"Substack import failed: {exc}", file=sys.stderr)
        sys.exit(1)
