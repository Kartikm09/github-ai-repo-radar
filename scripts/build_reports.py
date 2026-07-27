from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from github_ai_repo_radar.reporting import build_outputs


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Markdown and static dashboard artifacts.")
    parser.add_argument("--snapshot", type=Path, default=Path("data/top_100_repositories.json"))
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    build_outputs(args.snapshot, args.root)
    print(f"Built reports and dashboard data from {args.snapshot}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
