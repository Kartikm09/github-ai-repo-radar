from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Iterable

from .github_client import GitHubClient


def load_search_specs(path: Path) -> list[dict[str, str]]:
    """Load and validate the repository search catalogue."""
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("search query file must contain a non-empty JSON array")
    for row in rows:
        if (
            not isinstance(row, dict)
            or not row.get("id")
            or not row.get("theme")
            or not row.get("query")
        ):
            raise ValueError("each search query needs non-empty id, theme, and query fields")
    return rows


RELEVANCE_PATTERNS = (
    r"\bagents?\b",
    r"\bagentic\b",
    r"\bai\b",
    r"\bartificial intelligence\b",
    r"\bclaude\b",
    r"\bcodex\b",
    r"\bcopilot\b",
    r"\bllm\b",
    r"\bmcp\b",
    r"model context protocol",
    r"\bn8n\b",
    r"\bsupabase\b",
    r"\blow[- ]code\b",
    r"\bno[- ]code\b",
    r"\bworkflow automation\b",
    r"\blegal\b",
    r"\blaw\b",
    r"\bcontract review\b",
    r"\bcase law\b",
    r"\bcitation verification\b",
    r"\bretrieval[- ]augmented\b",
    r"\brag\b",
    r"\bprompt injection\b",
    r"\btool calling\b",
)

THEME_PATTERNS = {
    "agent-engineering": (
        r"\bagents?\b",
        r"\bagentic\b",
        r"\bmcp\b",
        r"model context protocol",
        r"\bcodex\b",
        r"\bclaude\b",
        r"\bcopilot\b",
        r"\bskills?\b",
        r"\btool calling\b",
    ),
    "evaluation-security": (
        r"\bevals?\b",
        r"\bevaluation\b",
        r"\bbenchmark\b",
        r"\bsecurity\b",
        r"\bsafety\b",
        r"\bguardrails?\b",
        r"\bgovernance\b",
        r"\bprompt injection\b",
        r"\bred[- ]team",
        r"\bsandbox",
    ),
    "low-code-automation": (
        r"\bn8n\b",
        r"\bsupabase\b",
        r"\blow[- ]code\b",
        r"\bno[- ]code\b",
        r"\bworkflow",
        r"\bautomation\b",
        r"\bzapier\b",
        r"\bmake\.com\b",
        r"\bwebhooks?\b",
        r"\bintegrations?\b",
    ),
    "legal-ai": (
        r"\blegal",
        r"\blaw",
        r"\blawyers?\b",
        r"\bcounsels?\b",
        r"\bcontracts?\b",
        r"\bcase law\b",
        r"\bcourts?\b",
        r"\bregulations?\b",
        r"\bpatents?\b",
        r"\bjudgments?\b",
    ),
}


def _relevance_score(item: dict[str, Any]) -> int:
    name = str(item.get("name") or "").casefold()
    description = str(item.get("description") or "").casefold()
    topics = " ".join(item.get("topics") or []).casefold()
    return sum(
        3 * bool(re.search(pattern, name))
        + 2 * bool(re.search(pattern, description))
        + bool(re.search(pattern, topics))
        for pattern in RELEVANCE_PATTERNS
    )


def _theme_relevance(item: dict[str, Any]) -> dict[str, int]:
    name = str(item.get("name") or "").casefold()
    description = str(item.get("description") or "").casefold()
    topics = " ".join(item.get("topics") or []).casefold()
    return {
        theme: sum(
            3 * bool(re.search(pattern, name))
            + 2 * bool(re.search(pattern, description))
            + bool(re.search(pattern, topics))
            for pattern in patterns
        )
        for theme, patterns in THEME_PATTERNS.items()
    }


def _project_kind(item: dict[str, Any]) -> str:
    name = str(item.get("name") or "").casefold()
    description = str(item.get("description") or "").casefold()
    if name.startswith("awesome-") or "curated list" in description or "awesome list" in description:
        return "ecosystem-list"
    if "benchmark" in name or "benchmark" in description or "leaderboard" in name:
        return "benchmark"
    if "skill" in name or "skill pack" in description or "skills collection" in description:
        return "skill-pack"
    if "paper" in description or "research code" in description:
        return "research"
    return "software"


def _normalize(item: dict[str, Any], search_id: str, theme: str) -> dict[str, Any]:
    license_data = item.get("license") or {}
    return {
        "full_name": item["full_name"],
        "name": item["name"],
        "owner": item["owner"]["login"],
        "url": item["html_url"],
        "description": item.get("description") or "",
        "homepage": item.get("homepage") or "",
        "stars": int(item.get("stargazers_count", 0)),
        "forks": int(item.get("forks_count", 0)),
        "open_issues": int(item.get("open_issues_count", 0)),
        "language": item.get("language") or "",
        "license": license_data.get("spdx_id") or "",
        "topics": sorted(item.get("topics") or []),
        "default_branch": item.get("default_branch") or "",
        "created_at": item.get("created_at") or "",
        "updated_at": item.get("updated_at") or "",
        "pushed_at": item.get("pushed_at") or "",
        "archived": bool(item.get("archived")),
        "is_fork": bool(item.get("fork")),
        "matched_searches": [search_id],
        "matched_themes": [theme],
        "theme_search_counts": {theme: 1},
        "direct_relevance_score": _relevance_score(item),
        "theme_relevance": _theme_relevance(item),
        "project_kind": _project_kind(item),
    }


def discover_repositories(
    client: GitHubClient,
    search_specs: Iterable[dict[str, str]],
    *,
    min_stars: int,
    max_stars: int,
    pushed_since: str,
    per_query: int = 100,
) -> list[dict[str, Any]]:
    """Discover and deduplicate recently active repositories in a fixed star band."""
    by_name: dict[str, dict[str, Any]] = {}
    for spec in search_specs:
        query = (
            f'{spec["query"]} stars:{min_stars}..{max_stars} '
            f"pushed:>={pushed_since} archived:false fork:false"
        )
        payload = client.get_json(
            "/search/repositories",
            {"q": query, "sort": "updated", "order": "desc", "per_page": per_query},
        )
        for item in payload.get("items", []):
            normalized = _normalize(item, spec["id"], spec["theme"])
            existing = by_name.get(normalized["full_name"].casefold())
            if existing:
                was_new_search = spec["id"] not in existing["matched_searches"]
                existing["matched_searches"] = sorted(
                    set(existing["matched_searches"]) | {spec["id"]}
                )
                existing["matched_themes"] = sorted(
                    set(existing["matched_themes"]) | {spec["theme"]}
                )
                if was_new_search:
                    existing["theme_search_counts"][spec["theme"]] = (
                        existing["theme_search_counts"].get(spec["theme"], 0) + 1
                    )
            else:
                by_name[normalized["full_name"].casefold()] = normalized

    candidates = [
        row
        for row in by_name.values()
        if min_stars <= row["stars"] <= max_stars
        and not row["archived"]
        and not row["is_fork"]
        and (row["direct_relevance_score"] >= 2 or len(row["matched_searches"]) >= 3)
    ]
    candidates.sort(
        key=lambda row: (
            len(row["matched_searches"]),
            max(row["theme_relevance"].values()),
            row["direct_relevance_score"],
            row["pushed_at"],
            row["stars"],
        ),
        reverse=True,
    )
    return candidates
