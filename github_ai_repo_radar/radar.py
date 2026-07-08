from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from statistics import mean
from typing import Any


@dataclass(frozen=True)
class RepoScore:
    name: str
    score: int
    decision: str
    strengths: list[str]
    risks: list[str]
    next_step: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _days_since(iso_date: str, now: datetime | None = None) -> int:
    if not iso_date:
        return 9999
    now = now or datetime.now(timezone.utc)
    value = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
    return max(0, (now - value).days)


def score_repo(repo: dict[str, Any], now: datetime | None = None) -> RepoScore:
    name = str(repo.get("name", "unknown"))
    stars = int(repo.get("stars", 0))
    forks = int(repo.get("forks", 0))
    open_issues = int(repo.get("open_issues", 0))
    days = _days_since(str(repo.get("pushed_at", "")), now)
    license_id = str(repo.get("license", "") or "")
    docs = bool(repo.get("has_docs", False))
    website = bool(repo.get("has_website", False))
    requires_account = bool(repo.get("requires_account", False))
    destructive_actions = bool(repo.get("can_take_external_actions", False))
    workflow_fit = int(repo.get("workflow_fit", 0))

    score = 0
    strengths: list[str] = []
    risks: list[str] = []

    score += min(20, stars // 2500)
    if stars >= 10000:
        strengths.append("strong public interest")
    if forks >= 500:
        score += 8
        strengths.append("active fork ecosystem")
    if days <= 14:
        score += 25
        strengths.append("recently active")
    elif days <= 60:
        score += 12
        strengths.append("moderately recent activity")
    else:
        risks.append("stale recent activity")
    if license_id and license_id != "NOASSERTION":
        score += 15
        strengths.append(f"license declared: {license_id}")
    else:
        risks.append("license unclear")
    if docs:
        score += 12
        strengths.append("docs present")
    else:
        risks.append("docs need review")
    if website:
        score += 8
        strengths.append("website or demo present")
    score += min(12, workflow_fit)
    if open_issues > max(40, stars // 300):
        risks.append("high open-issue load relative to project size")
        score -= 8
    if requires_account:
        risks.append("requires account, API key, or local credential handling")
        score -= 5
    if destructive_actions:
        risks.append("can perform external actions; approval gates required")
        score -= 10

    score = max(0, min(100, score))
    if score >= 75 and not destructive_actions:
        decision = "try_now"
        next_step = "Run a sandbox install or read-only demo with synthetic data."
    elif score >= 45:
        decision = "watch"
        next_step = "Track activity and run a read-only review before adoption."
    else:
        decision = "avoid_for_now"
        next_step = "Do not install; document blockers and safer alternatives."
    return RepoScore(name, score, decision, strengths, risks, next_step)


def summarize_repos(rows: list[dict[str, Any]]) -> dict[str, Any]:
    scores = [score_repo(row).to_dict() for row in rows]
    return {
        "count": len(scores),
        "average_score": round(mean(item["score"] for item in scores), 1) if scores else 0,
        "decisions": {label: sum(1 for item in scores if item["decision"] == label) for label in ("try_now", "watch", "avoid_for_now")},
        "repos": scores,
    }
