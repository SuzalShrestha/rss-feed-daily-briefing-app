from __future__ import annotations

import asyncio
import re
from datetime import datetime, timezone, timedelta
from typing import Any

import feedparser
from dateutil import parser as dateparser


def _parse_score(entry: Any) -> int:
    """Reddit RSS doesn't expose score directly; return 0 as sentinel."""
    return 0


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


def _clean_summary(html: str) -> str:
    text = re.sub(r"<[^>]+>", "", html or "")
    text = text.strip()
    return text[:280] + "…" if len(text) > 280 else text


async def fetch_subreddit(sub: str, top_n: int = 5) -> list[dict[str, Any]]:
    url = f"https://www.reddit.com/r/{sub}/top/.rss?t=day&limit={top_n * 2}"
    loop = asyncio.get_event_loop()
    feed = await loop.run_in_executor(None, lambda: feedparser.parse(
        url, request_headers={"User-Agent": "daily-briefing/1.0"}
    ))

    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    items = []
    for entry in feed.entries[:top_n]:
        title = (entry.get("title") or "").strip()
        link = entry.get("link") or ""
        if not title or not link:
            continue
        pub = _parse_date(entry)
        if pub is not None and pub < cutoff:
            continue
        summary = _clean_summary(entry.get("summary") or "")
        items.append({
            "title": title,
            "url": link,
            "source": f"r/{sub}",
            "category": "Reddit",
            "summary": summary,
            "published": pub,
            "score": None,
        })
    return items


async def fetch_all(subs: list[str], top_n: int = 5) -> list[dict[str, Any]]:
    tasks = [fetch_subreddit(sub, top_n) for sub in subs]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    items: list[dict[str, Any]] = []
    for sub, result in zip(subs, results):
        if isinstance(result, Exception):
            print(f"  [reddit] warning: failed to fetch r/{sub}: {result}")
        else:
            items.extend(result)
    return items
