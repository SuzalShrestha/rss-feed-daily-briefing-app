#!/usr/bin/env python3
"""Daily briefing generator — aggregates RSS, HN, Reddit, and GitHub trending."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Allow running from the project root
sys.path.insert(0, str(Path(__file__).parent))

from src import config as cfg_module
from src.fetchers import rss, hackernews, reddit, github
from src.renderer import markdown


async def main() -> None:
    config_path = Path(__file__).parent / "config.yaml"
    config = cfg_module.load(config_path)

    print("Fetching briefing sources...")

    hn_task = hackernews.fetch(
        min_score=config["hn_min_score"],
        top_n=config["hn_top_n"],
    )
    rss_task = rss.fetch_all(config["feeds"])
    reddit_task = reddit.fetch_all(
        subs=config["reddit_subs"],
        top_n=config["reddit_top_n"],
    )
    github_task = github.fetch_trending(
        languages=config["github_trending_languages"],
        top_n=config["github_top_n"],
    )

    hn_items, rss_items, reddit_items, github_items = await asyncio.gather(
        hn_task, rss_task, reddit_task, github_task
    )

    all_items = [*hn_items, *rss_items, *reddit_items, *github_items]
    print(f"  {len(hn_items)} HN stories, {len(rss_items)} RSS items, "
          f"{len(reddit_items)} Reddit posts, {len(github_items)} GitHub repos")

    out_path = markdown.render(all_items, config["output_dir"])
    print(f"\nBriefing saved to: {out_path}")


if __name__ == "__main__":
    asyncio.run(main())
