from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import httpx

_BASE = "https://hacker-news.firebaseio.com/v0"


async def _fetch_item(client: httpx.AsyncClient, item_id: int) -> dict[str, Any] | None:
    try:
        r = await client.get(f"{_BASE}/item/{item_id}.json", timeout=8.0)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


async def fetch(min_score: int = 100, top_n: int = 15) -> list[dict[str, Any]]:
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{_BASE}/topstories.json", timeout=10.0)
        r.raise_for_status()
        ids: list[int] = r.json()[:60]  # check top 60 to find enough above threshold

        import asyncio
        raw_items = await asyncio.gather(*[_fetch_item(client, i) for i in ids])

    items = []
    for raw in raw_items:
        if not raw:
            continue
        score = raw.get("score", 0) or 0
        if score < min_score:
            continue
        url = raw.get("url") or f"https://news.ycombinator.com/item?id={raw['id']}"
        published = None
        if raw.get("time"):
            published = datetime.fromtimestamp(raw["time"], tz=timezone.utc)
        items.append({
            "title": (raw.get("title") or "").strip(),
            "url": url,
            "source": "Hacker News",
            "category": "Hacker News",
            "summary": "",
            "published": published,
            "score": score,
        })

    items.sort(key=lambda x: x["score"] or 0, reverse=True)
    return items[:top_n]
