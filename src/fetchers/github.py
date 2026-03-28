from __future__ import annotations

from typing import Any

import httpx
from bs4 import BeautifulSoup


async def fetch_trending(languages: list[str], top_n: int = 10) -> list[dict[str, Any]]:
    repos: list[dict[str, Any]] = []
    seen: set[str] = set()

    async with httpx.AsyncClient(
        headers={"User-Agent": "daily-briefing/1.0"},
        follow_redirects=True,
        timeout=15.0,
    ) as client:
        urls = ["https://github.com/trending?since=daily"]
        for lang in languages:
            urls.append(f"https://github.com/trending/{lang}?since=daily")

        for url in urls:
            try:
                r = await client.get(url)
                r.raise_for_status()
            except Exception as e:
                print(f"  [github] warning: failed to fetch {url}: {e}")
                continue

            soup = BeautifulSoup(r.text, "html.parser")
            for article in soup.select("article.Box-row"):
                name_tag = article.select_one("h2 a")
                if not name_tag:
                    continue
                repo_path = name_tag.get("href", "").strip("/")
                if not repo_path or repo_path in seen:
                    continue
                seen.add(repo_path)

                desc_tag = article.select_one("p")
                description = desc_tag.get_text(strip=True) if desc_tag else ""

                lang_tag = article.select_one("[itemprop='programmingLanguage']")
                language = lang_tag.get_text(strip=True) if lang_tag else ""

                stars_tag = article.select_one("a[href$='/stargazers']")
                total_stars = stars_tag.get_text(strip=True).replace(",", "") if stars_tag else ""

                stars_today_tag = article.select_one("span.d-inline-block.float-sm-right")
                stars_today = ""
                if stars_today_tag:
                    txt = stars_today_tag.get_text(strip=True)
                    stars_today = txt.replace("stars today", "").replace("star today", "").strip()

                repos.append({
                    "title": repo_path,
                    "url": f"https://github.com/{repo_path}",
                    "source": "GitHub Trending",
                    "category": "GitHub",
                    "summary": description,
                    "published": None,
                    "score": None,
                    "language": language,
                    "stars_today": stars_today,
                    "total_stars": total_stars,
                })

                if len(repos) >= top_n:
                    break

            if len(repos) >= top_n:
                break

    return repos[:top_n]
