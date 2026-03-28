from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def load(path: str | Path = "config.yaml") -> dict[str, Any]:
    with open(path) as f:
        cfg = yaml.safe_load(f)

    required = ["output_dir", "feeds", "reddit_subs"]
    for key in required:
        if key not in cfg:
            raise ValueError(f"config.yaml missing required key: {key}")

    cfg.setdefault("hn_min_score", 100)
    cfg.setdefault("hn_top_n", 15)
    cfg.setdefault("reddit_min_score", 200)
    cfg.setdefault("reddit_top_n", 5)
    cfg.setdefault("github_top_n", 10)
    cfg.setdefault("github_trending_languages", ["python", "typescript"])

    return cfg
