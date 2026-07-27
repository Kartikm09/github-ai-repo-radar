from __future__ import annotations

import json
import sys
from pathlib import Path

from .radar import summarize_repos


def score_main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/video_repo_sample.json")
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Unable to load {path}: {exc}", file=sys.stderr)
        return 2
    if not isinstance(rows, list):
        print("Input must be a JSON array of repository records.", file=sys.stderr)
        return 2
    print(json.dumps(summarize_repos(rows), indent=2, sort_keys=True))
    return 0
