from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from github_ai_repo_radar import summarize_repos


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/video_repo_sample.json")
    rows = json.loads(path.read_text(encoding="utf-8"))
    summary = summarize_repos(rows)
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
