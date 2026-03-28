from __future__ import annotations

from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any


_CATEGORY_ORDER = [
    "Hacker News",
    "AI/ML",
    "Tech",
    "Science",
    "Finance",
    "Reddit",
    "GitHub",
]


def _deduplicate(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    result = []
    for item in items:
        url = item["url"].rstrip("/")
        if url not in seen:
            seen.add(url)
            result.append(item)
    return result


def _render_hn_item(item: dict[str, Any]) -> str:
    score = f" — **{item['score']} pts**" if item.get("score") else ""
    return f"- [{item['title']}]({item['url']}){score}"


def _render_feed_item(item: dict[str, Any]) -> str:
    source = f" *({item['source']})*" if item.get("source") else ""
    summary = f"\n  {item['summary']}" if item.get("summary") else ""
    return f"- [{item['title']}]({item['url']}){source}{summary}"


def _render_reddit_item(item: dict[str, Any]) -> str:
    sub = item.get("source", "reddit")
    return f"- [{item['title']}]({item['url']}) — {sub}"


def _render_github_item(item: dict[str, Any]) -> str:
    lang = f" `{item['language']}`" if item.get("language") else ""
    stars = f" — ⭐ {item['stars_today']} today" if item.get("stars_today") else ""
    desc = f" — {item['summary']}" if item.get("summary") else ""
    return f"- **[{item['title']}]({item['url']})**{lang}{stars}{desc}"


def render(all_items: list[dict[str, Any]], output_dir: str | Path) -> Path:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    today = date.today().isoformat()
    out_path = output_dir / f"{today}.md"

    items = _deduplicate(all_items)

    by_category: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        by_category[item["category"]].append(item)

    lines = [f"# Daily Briefing — {today}", ""]

    for category in _CATEGORY_ORDER:
        cat_items = by_category.get(category, [])
        if not cat_items:
            continue

        lines.append(f"## {category}")
        lines.append("")
        for item in cat_items:
            if category == "Hacker News":
                lines.append(_render_hn_item(item))
            elif category == "Reddit":
                lines.append(_render_reddit_item(item))
            elif category == "GitHub":
                lines.append(_render_github_item(item))
            else:
                lines.append(_render_feed_item(item))
        lines.append("")

    # Any leftover categories not in the defined order
    for category, cat_items in by_category.items():
        if category not in _CATEGORY_ORDER and cat_items:
            lines.append(f"## {category}")
            lines.append("")
            for item in cat_items:
                lines.append(_render_feed_item(item))
            lines.append("")

    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path
