# Daily Briefing

A lightweight CLI tool that aggregates content from Hacker News, Reddit, RSS feeds, and GitHub Trending into a single dated Markdown file — delivered every morning via a macOS LaunchAgent.

## What It Does

Each run fetches:

- **Hacker News** — top stories above a configurable score threshold
- **RSS feeds** — articles from the last 24 hours across AI/ML, Tech, Science, and Finance sources (with noise filtering for ads/deals)
- **Reddit** — top posts from the day across configured subreddits
- **GitHub Trending** — trending repositories by language

All results are deduplicated, sorted by category, and written to a Markdown file named `YYYY-MM-DD.md` in your configured output directory.

## Output

```
~/daily-briefing/
└── 2026-03-28.md
```

The file is structured like:

```markdown
# Daily Briefing — 2026-03-28

## Hacker News

- [Story title](https://...) — **342 pts**

## AI/ML

- [Article title](https://...) *(Anthropic Blog)*
  Brief summary of the article...

## GitHub

- **[owner/repo](https://github.com/...)** `python` — ⭐ 245 today — Repo description
```

## Setup

### 1. Clone and install dependencies

```bash
git clone https://github.com/yourusername/daily-briefing.git
cd daily-briefing
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure

Copy and edit `config.yaml`:

```yaml
output_dir: ~/daily-briefing    # where .md files are saved

# Hacker News
hn_min_score: 100               # minimum score to include a story
hn_top_n: 15                    # max stories to include

# Reddit
reddit_top_n: 5                 # top posts per subreddit
reddit_subs:
  - MachineLearning
  - programming
  - technology

# GitHub Trending
github_top_n: 10
github_trending_languages:
  - python
  - typescript
  - go
  - rust

# RSS Feeds
feeds:
  - name: Anthropic Blog
    url: https://www.anthropic.com/rss.xml
    category: AI/ML
  # add more feeds here...
```

### 3. Run manually

```bash
python briefing.py
```

### 4. Schedule with macOS LaunchAgent (optional)

The included `com.sujal.dailybriefing.plist` runs the briefing at 7:00 AM daily.

**Edit the plist** to replace the paths with your own:

```xml
<string>/path/to/your/repo/.venv/bin/python</string>
<string>/path/to/your/repo/briefing.py</string>
```

Then install and load it:

```bash
cp com.sujal.dailybriefing.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.sujal.dailybriefing.plist
```

To unload:

```bash
launchctl unload ~/Library/LaunchAgents/com.sujal.dailybriefing.plist
```

Logs are written to `briefing.log` and `briefing.error.log` in the project directory.

## Project Structure

```
daily-briefing/
├── briefing.py                  # entry point
├── config.yaml                  # configuration
├── requirements.txt
├── com.sujal.dailybriefing.plist  # macOS LaunchAgent
└── src/
    ├── config.py                # config loader with validation
    ├── fetchers/
    │   ├── hackernews.py        # HN Firebase API
    │   ├── rss.py               # feedparser-based RSS fetcher
    │   ├── reddit.py            # Reddit RSS (top posts, 24h)
    │   └── github.py            # GitHub Trending scraper
    └── renderer/
        └── markdown.py          # deduplication + Markdown output
```

## Configuration Reference

| Key | Default | Description |
|-----|---------|-------------|
| `output_dir` | *(required)* | Directory where briefing files are saved |
| `feeds` | *(required)* | List of RSS feeds with `name`, `url`, `category` |
| `reddit_subs` | *(required)* | List of subreddit names |
| `hn_min_score` | `100` | Minimum HN score to include a story |
| `hn_top_n` | `15` | Max HN stories per run |
| `reddit_top_n` | `5` | Max posts per subreddit |
| `github_top_n` | `10` | Max GitHub trending repos |
| `github_trending_languages` | `["python", "typescript"]` | Languages to filter trending repos |

## Dependencies

| Package | Purpose |
|---------|---------|
| `feedparser` | RSS/Atom feed parsing |
| `httpx` | Async HTTP client (HN API, GitHub) |
| `beautifulsoup4` | HTML parsing for GitHub Trending |
| `PyYAML` | Config file parsing |
| `python-dateutil` | Flexible date parsing from feed entries |

## Notes

- All fetches run concurrently via `asyncio.gather` for fast execution.
- RSS items older than 24 hours are filtered out.
- RSS feed items matching ad/deal patterns (coupons, promo codes, etc.) are automatically filtered.
- Duplicate URLs across sources are deduplicated before rendering.
- GitHub Trending is scraped via HTML parsing — GitHub may change their markup, which could break this fetcher.
