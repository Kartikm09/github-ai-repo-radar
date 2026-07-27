from __future__ import annotations

import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .github_client import GitHubApiError, GitHubClient


PERMISSIVE_LICENSES = {"Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "MIT"}
COPYLEFT_LICENSES = {"AGPL-3.0", "GPL-2.0", "GPL-3.0", "LGPL-2.1", "LGPL-3.0"}


def verification_tier(row: dict[str, Any]) -> str:
    """Classify the strength of observable public evidence.

    This deliberately describes evidence, not whether a third-party project is
    correct or safe. The radar never executes discovered repositories.
    """
    operational_signals = sum(
        bool(row.get(key))
        for key in ("has_tests", "has_ci", "has_release", "homepage_reachable")
    )
    if row.get("latest_ci_conclusion") == "success" and operational_signals >= 2:
        return "strong_public_evidence"
    if operational_signals >= 1:
        return "substantiated_public_evidence"
    return "metadata_only"


def _days_since(value: str, now: datetime | None = None) -> int:
    now = now or datetime.now(timezone.utc)
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return max(0, (now - parsed).days)


def _license_posture(spdx_id: str) -> str:
    if spdx_id in PERMISSIVE_LICENSES:
        return "permissive"
    if spdx_id in COPYLEFT_LICENSES:
        return "copyleft_review_required"
    if not spdx_id or spdx_id == "NOASSERTION":
        return "unknown_do_not_copy"
    return "review_required"


def _check_homepage(url: str, timeout: float = 8.0) -> dict[str, Any]:
    if not url or not url.startswith(("https://", "http://")):
        return {"homepage_reachable": False, "homepage_status": None}
    request = Request(
        url,
        headers={"User-Agent": "github-ai-repo-radar/0.2", "Range": "bytes=0-2048"},
        method="GET",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            return {
                "homepage_reachable": 200 <= response.status < 400,
                "homepage_status": response.status,
            }
    except HTTPError as exc:
        return {"homepage_reachable": False, "homepage_status": exc.code}
    except (URLError, TimeoutError, socket.timeout, ValueError):
        return {"homepage_reachable": False, "homepage_status": None}


def score_verified_repository(row: dict[str, Any]) -> tuple[int, list[str], list[str]]:
    """Score evidence quality without claiming that third-party code was executed."""
    score = 0
    strengths: list[str] = []
    risks: list[str] = []

    days = _days_since(row["pushed_at"])
    if days <= 14:
        score += 20
        strengths.append("pushed within 14 days")
    elif days <= 45:
        score += 15
        strengths.append("pushed within 45 days")
    elif days <= 90:
        score += 10
        strengths.append("pushed within 90 days")

    score += min(12, len(row["matched_searches"]) * 3)
    if len(row["matched_searches"]) >= 2:
        strengths.append("matched multiple research themes")

    score += min(8, int(row.get("direct_relevance_score", 0)))

    if row["license_posture"] == "permissive":
        score += 12
        strengths.append(f'declared permissive license: {row["license"]}')
    elif row["license_posture"] == "unknown_do_not_copy":
        risks.append("license missing or unclear; do not copy implementation")
    else:
        score += 4
        risks.append("license requires project-specific reuse review")

    for key, points, label in (
        ("has_readme", 10, "README present"),
        ("has_tests", 10, "test directory present"),
        ("has_ci", 10, "GitHub Actions evidence present"),
        ("has_release", 8, "published release present"),
        ("homepage_reachable", 5, "homepage or demo reachable"),
    ):
        if row.get(key):
            score += points
            strengths.append(label)

    if row.get("latest_ci_conclusion") == "success":
        score += 8
        strengths.append("latest visible GitHub Actions run succeeded")
    elif row.get("has_ci") and row.get("latest_ci_conclusion") not in {None, "success"}:
        risks.append(f'latest visible CI conclusion: {row.get("latest_ci_conclusion")}')

    if row["stars"] >= 300:
        score += 5
    if row["forks"] >= 20:
        score += 3
    if row["open_issues"] > max(80, row["stars"] // 2):
        risks.append("large open-issue load for this star band")
        score -= 5

    return max(0, min(100, score)), strengths, risks


def verify_repository(
    client: GitHubClient,
    candidate: dict[str, Any],
    *,
    check_homepage: bool,
) -> dict[str, Any]:
    """Verify public evidence without cloning or running untrusted repository code."""
    row = dict(candidate)
    full_name = row["full_name"]
    root = client.get_json(f"/repos/{full_name}/contents")
    root_names = {entry.get("name", "").casefold() for entry in root if isinstance(entry, dict)}
    workflow_payload = client.get_json(
        f"/repos/{full_name}/actions/runs", {"per_page": 1}, allow_not_found=True
    )
    latest_runs = (workflow_payload or {}).get("workflow_runs", [])
    release = client.get_json(f"/repos/{full_name}/releases/latest", allow_not_found=True)

    row.update(
        {
            "url_reachable": True,
            "has_readme": any(name.startswith("readme") for name in root_names),
            "has_tests": any(name in root_names for name in {"test", "tests", "spec", "specs"}),
            "has_ci": bool(latest_runs),
            "latest_ci_conclusion": latest_runs[0].get("conclusion") if latest_runs else None,
            "latest_ci_url": latest_runs[0].get("html_url") if latest_runs else "",
            "has_release": bool(release),
            "latest_release": release.get("tag_name") if release else "",
            "license_posture": _license_posture(row["license"]),
            "verification_scope": "public metadata and endpoint evidence; source code not executed",
        }
    )
    row.update(_check_homepage(row["homepage"]) if check_homepage else {
        "homepage_reachable": False,
        "homepage_status": None,
    })
    row["verification_tier"] = verification_tier(row)
    score, strengths, risks = score_verified_repository(row)
    row.update({"evidence_score": score, "strengths": strengths, "risks": risks})
    return row


def verify_repositories(
    client: GitHubClient,
    candidates: list[dict[str, Any]],
    *,
    workers: int = 4,
    check_homepages: bool = True,
) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    verified: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []
    with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:
        futures = {
            executor.submit(
                verify_repository,
                client,
                candidate,
                check_homepage=check_homepages,
            ): candidate["full_name"]
            for candidate in candidates
        }
        for future in as_completed(futures):
            full_name = futures[future]
            try:
                verified.append(future.result())
            except (GitHubApiError, ValueError) as exc:
                failures.append({"full_name": full_name, "error": str(exc)[:500]})
    verified.sort(
        key=lambda row: (row["evidence_score"], len(row["matched_searches"]), row["stars"]),
        reverse=True,
    )
    return verified, failures
