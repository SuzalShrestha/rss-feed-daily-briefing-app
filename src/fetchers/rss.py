from __future__ import annotations

import asyncio
import re
from datetime import datetime, timezone, timedelta
from typing import Any

import feedparser
from dateutil import parser as dateparser

_NOISE_PATTERNS = re.compile(
    r"\b(coupon|promo code|% off|deal|sale|discount|review:|"
    r"best buy|gift guide|how to buy|where to buy)\b",
    re.IGNORECASE,
)


def _parse_date(entry: Any) -> datetime | None:
    for field in ("published", "updated"):
        raw = getattr(entry, field, None) or entry.get(field)
        if raw:
            try:
                dt = dateparser.parse(raw)
                if dt and dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt
            except Exception:
                continue
    return None


def _entry_to_item(entry: Any, source: str, category: str) -> dict[str, Any]:
    summary = ""
    if hasattr(entry, "summary"):
        summary = re.sub(r"<[^>]+>", "", entry.summary or "").strip()
        summary = summary[:280] + "…" if len(summary) > 280 else summary

    return {
        "title": (entry.get("title") or "").strip(),
        "url": entry.get("link") or "",
        "source": source,
        "category": category,
        "summary": summary,
        "published": _parse_date(entry),
        "score": None,
    }


async def fetch_feed(url: str, name: str, category: str) -> list[dict[str, Any]]:
    loop = asyncio.get_event_loop()
    # feedparser is sync; run in executor to avoid blocking
    feed = await loop.run_in_executor(None, feedparser.parse, url)

    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    items = []
    for entry in feed.entries:
        item = _entry_to_item(entry, name, category)
        if not item["title"] or not item["url"]:
            continue
        if _NOISE_PATTERNS.search(item["title"]):
            continue
        pub = item["published"]
        if pub is None or pub >= cutoff:
            items.append(item)
    return items


async def fetch_all(feeds: list[dict[str, Any]]) -> list[dict[str, Any]]:
    tasks = [fetch_feed(f["url"], f["name"], f["category"]) for f in feeds]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    items: list[dict[str, Any]] = []
    for feed, result in zip(feeds, results):
        if isinstance(result, Exception):
            print(f"  [rss] warning: failed to fetch {feed['name']}: {result}")
        else:
            items.extend(result)
    return items
