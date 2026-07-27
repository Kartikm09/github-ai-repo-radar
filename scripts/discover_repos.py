from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from github_ai_repo_radar.discovery import discover_repositories, load_search_specs
from github_ai_repo_radar.github_client import GitHubClient
from github_ai_repo_radar.verification import verify_repositories


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Discover and verify public AI repositories.")
    parser.add_argument("--queries", type=Path, default=Path("data/search_queries.json"))
    parser.add_argument("--output", type=Path, default=Path("data/top_100_repositories.json"))
    parser.add_argument("--csv-output", type=Path, default=Path("data/top_100_repositories.csv"))
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--verify-pool", type=int, default=150)
    parser.add_argument("--min-stars", type=int, default=100)
    parser.add_argument("--max-stars", type=int, default=500)
    parser.add_argument("--pushed-since", default="2026-04-28")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--skip-homepages", action="store_true")
    return parser.parse_args()


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    fields = [
        "rank",
        "full_name",
        "url",
        "stars",
        "forks",
        "language",
        "license",
        "license_posture",
        "pushed_at",
        "evidence_score",
        "verification_tier",
        "has_readme",
        "has_tests",
        "has_ci",
        "latest_ci_conclusion",
        "has_release",
        "homepage_reachable",
        "matched_searches",
        "matched_themes",
        "project_kind",
        "direct_relevance_score",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            projected = {field: row.get(field, "") for field in fields}
            projected["matched_searches"] = "|".join(row.get("matched_searches", []))
            projected["matched_themes"] = "|".join(row.get("matched_themes", []))
            writer.writerow(projected)


def _select_balanced(rows: list[dict[str, object]], limit: int) -> list[dict[str, object]]:
    """Select a recruiter-friendly mix while capping list-only repositories."""
    quotas = {
        "agent-engineering": 40,
        "evaluation-security": 28,
        "low-code-automation": 20,
        "legal-ai": 12,
    }
    selected: list[dict[str, object]] = []
    selected_names: set[str] = set()
    ecosystem_lists = 0

    def add(row: dict[str, object]) -> bool:
        nonlocal ecosystem_lists
        full_name = str(row["full_name"])
        if full_name in selected_names:
            return False
        if row.get("verification_tier") == "metadata_only":
            return False
        if row.get("project_kind") == "ecosystem-list":
            if ecosystem_lists >= 5:
                return False
            ecosystem_lists += 1
        selected.append(row)
        selected_names.add(full_name)
        return True

    for theme in ("legal-ai", "low-code-automation", "evaluation-security", "agent-engineering"):
        count = 0
        theme_rows = sorted(
            rows,
            key=lambda row: (
                row.get("theme_relevance", {}).get(theme, 0),
                row.get("theme_search_counts", {}).get(theme, 0),
                row.get("evidence_score", 0),
            ),
            reverse=True,
        )
        for row in theme_rows:
            theme_score = row.get("theme_relevance", {}).get(theme, 0)
            search_count = row.get("theme_search_counts", {}).get(theme, 0)
            minimum_theme_score = 4 if theme == "legal-ai" else 2
            theme_eligible = theme_score >= minimum_theme_score or (
                theme != "legal-ai" and search_count >= 2
            )
            if theme_eligible and add(row):
                row["portfolio_theme"] = theme
                count += 1
                if count >= quotas[theme]:
                    break

    for row in rows:
        if len(selected) >= limit:
            break
        if add(row):
            scores = row.get("theme_relevance", {})
            eligible_scores = dict(scores)
            if eligible_scores.get("legal-ai", 0) < 4:
                eligible_scores["legal-ai"] = -1
            row["portfolio_theme"] = (
                max(eligible_scores, key=eligible_scores.get) if eligible_scores else "agent-engineering"
            )
    selected.sort(
        key=lambda row: (
            row.get("evidence_score", 0),
            row.get("latest_ci_conclusion") == "success",
            len(row.get("matched_searches", [])),
            row.get("stars", 0),
        ),
        reverse=True,
    )
    return selected[:limit]


def _build_verification_pool(
    candidates: list[dict[str, object]], pool_size: int
) -> list[dict[str, object]]:
    """Reserve verification capacity for every portfolio theme before global fill."""
    selected: list[dict[str, object]] = []
    selected_names: set[str] = set()
    per_theme = max(1, pool_size // 4)
    for theme in ("legal-ai", "low-code-automation", "evaluation-security", "agent-engineering"):
        theme_rows = sorted(
            candidates,
            key=lambda row: (
                row.get("theme_relevance", {}).get(theme, 0),
                row.get("theme_search_counts", {}).get(theme, 0),
                len(row.get("matched_searches", [])),
                row.get("stars", 0),
            ),
            reverse=True,
        )
        added = 0
        for row in theme_rows:
            theme_score = row.get("theme_relevance", {}).get(theme, 0)
            search_count = row.get("theme_search_counts", {}).get(theme, 0)
            full_name = str(row["full_name"])
            if full_name in selected_names or (theme_score < 2 and search_count < 2):
                continue
            selected.append(row)
            selected_names.add(full_name)
            added += 1
            if added >= per_theme:
                break
    for row in candidates:
        if len(selected) >= pool_size:
            break
        full_name = str(row["full_name"])
        if full_name not in selected_names:
            selected.append(row)
            selected_names.add(full_name)
    return selected[:pool_size]


def main() -> int:
    args = _parse_args()
    if not os.getenv("GITHUB_TOKEN"):
        print("GITHUB_TOKEN is required for reproducible authenticated discovery.", file=sys.stderr)
        return 2
    if args.limit < 1 or args.verify_pool < args.limit:
        print("--limit must be positive and --verify-pool must be at least --limit", file=sys.stderr)
        return 2

    client = GitHubClient()
    specs = load_search_specs(args.queries)
    candidates = discover_repositories(
        client,
        specs,
        min_stars=args.min_stars,
        max_stars=args.max_stars,
        pushed_since=args.pushed_since,
    )
    verification_pool = _build_verification_pool(candidates, args.verify_pool)
    verified, failures = verify_repositories(
        client,
        verification_pool,
        workers=args.workers,
        check_homepages=not args.skip_homepages,
    )
    selected = _select_balanced(verified, args.limit)
    for index, row in enumerate(selected, start=1):
        row["rank"] = index

    snapshot = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "methodology": {
            "star_band": [args.min_stars, args.max_stars],
            "pushed_since": args.pushed_since,
            "searches": len(specs),
            "discovered_unique": len(candidates),
            "verified_pool": min(len(candidates), args.verify_pool),
            "selected": len(selected),
            "execution_policy": "No third-party repository code was cloned or executed.",
            "selection_policy": (
                "Every selected repository has README evidence plus at least one of: "
                "tests, visible CI history, a release, or a reachable project page."
            ),
        },
        "failures": failures,
        "repositories": selected,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    _write_csv(args.csv_output, selected)
    print(
        json.dumps(
            {
                "discovered_unique": len(candidates),
                "verified": len(verified),
                "selected": len(selected),
                "failures": len(failures),
                "output": str(args.output),
            },
            indent=2,
        )
    )
    return 0 if len(selected) == args.limit else 1


if __name__ == "__main__":
    raise SystemExit(main())
