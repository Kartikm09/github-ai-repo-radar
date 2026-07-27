from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any


THEME_LABELS = {
    "agent-engineering": "Agent engineering",
    "evaluation-security": "Evaluation and security",
    "low-code-automation": "Low-code automation",
    "legal-ai": "Legal AI",
}


def validate_snapshot(snapshot: dict[str, Any], expected_count: int | None = None) -> list[str]:
    """Return validation problems for a generated research snapshot."""
    problems: list[str] = []
    rows = snapshot.get("repositories")
    if not isinstance(rows, list):
        return ["repositories must be a list"]
    if expected_count is not None and len(rows) != expected_count:
        problems.append(f"expected {expected_count} repositories, found {len(rows)}")

    names: set[str] = set()
    ranks: list[int] = []
    for index, row in enumerate(rows, start=1):
        name = str(row.get("full_name") or "")
        if not name:
            problems.append(f"row {index} has no full_name")
        elif name.casefold() in names:
            problems.append(f"duplicate repository: {name}")
        names.add(name.casefold())
        ranks.append(int(row.get("rank", -1)))
        stars = int(row.get("stars", -1))
        if not 100 <= stars <= 500:
            problems.append(f"{name}: stars outside 100..500")
        if not row.get("url_reachable"):
            problems.append(f"{name}: GitHub API verification missing")
        if row.get("verification_tier") == "metadata_only":
            problems.append(f"{name}: metadata-only entry selected")
    if ranks != list(range(1, len(rows) + 1)):
        problems.append("ranks must be contiguous and ordered")
    return problems


def clean_room_blueprint(row: dict[str, Any]) -> dict[str, str]:
    """Turn public evidence into an original implementation direction."""
    theme = str(row.get("portfolio_theme", "agent-engineering"))
    patterns = {
        "agent-engineering": (
            "Inspect tool boundaries, configuration ergonomics, and extension points.",
            "Build an original, permission-aware agent component with deterministic fixtures.",
        ),
        "evaluation-security": (
            "Inspect failure taxonomies, report formats, and reproducibility controls.",
            "Build an original evaluator with synthetic attacks, explicit scoring, and audit traces.",
        ),
        "low-code-automation": (
            "Inspect connector contracts, retry handling, and operational visibility.",
            "Build an original workflow reliability module with synthetic events and approval gates.",
        ),
        "legal-ai": (
            "Inspect provenance, citation traceability, abstention, and reviewer workflows.",
            "Build an original synthetic legal-evaluation harness; never present it as legal advice.",
        ),
    }
    inspect, adaptation = patterns.get(theme, patterns["agent-engineering"])
    license_note = {
        "permissive": "Review the declared license before any reuse; prefer learning from concepts.",
        "copyleft_review_required": "Treat as study-only until project-specific copyleft review is complete.",
        "unknown_do_not_copy": "Do not copy code or documentation because licensing is unclear.",
    }.get(str(row.get("license_posture")), "Perform project-specific license review before reuse.")
    return {
        "inspect": inspect,
        "adaptation": adaptation,
        "boundary": f"{license_note} Do not copy branding, prose, interfaces, fixtures, or implementation.",
    }


def _summary(snapshot: dict[str, Any]) -> dict[str, Any]:
    rows = snapshot["repositories"]
    return {
        "themes": Counter(row["portfolio_theme"] for row in rows),
        "tiers": Counter(row["verification_tier"] for row in rows),
        "ci_success": sum(row.get("latest_ci_conclusion") == "success" for row in rows),
        "releases": sum(bool(row.get("has_release")) for row in rows),
        "tests": sum(bool(row.get("has_tests")) for row in rows),
        "homepages": sum(bool(row.get("homepage_reachable")) for row in rows),
        "permissive": sum(row.get("license_posture") == "permissive" for row in rows),
    }


def render_top_100(snapshot: dict[str, Any]) -> str:
    summary = _summary(snapshot)
    lines = [
        "# Top 100 Repository Evidence Radar",
        "",
        f"Generated: `{snapshot['generated_at']}`",
        "",
        "> This is a reproducible research snapshot, not an endorsement. Third-party source code was not executed.",
        "",
        "## Evidence Summary",
        "",
        f"- 100 repositories, each with **100-500 stars** and activity since `{snapshot['methodology']['pushed_since']}`.",
        f"- {summary['tiers'].get('strong_public_evidence', 0)} strong-evidence and {summary['tiers'].get('substantiated_public_evidence', 0)} substantiated-evidence entries.",
        f"- {summary['ci_success']} latest visible successful CI runs; {summary['releases']} releases; {summary['homepages']} reachable project pages.",
        f"- {summary['permissive']} declared permissive licenses. Unknown licensing is explicitly marked do-not-copy.",
        "",
        "## Ranked Catalogue",
        "",
        "| # | Repository | Theme | Stars | Evidence | Public signals | License |",
        "|---:|---|---|---:|---:|---|---|",
    ]
    for row in snapshot["repositories"]:
        signals = []
        if row.get("latest_ci_conclusion") == "success":
            signals.append("CI success")
        elif row.get("has_ci"):
            signals.append("CI history")
        if row.get("has_tests"):
            signals.append("tests")
        if row.get("has_release"):
            signals.append("release")
        if row.get("homepage_reachable"):
            signals.append("live page")
        lines.append(
            f"| {row['rank']} | [{row['full_name']}]({row['url']}) | "
            f"{THEME_LABELS.get(row['portfolio_theme'], row['portfolio_theme'])} | {row['stars']} | "
            f"{row['evidence_score']} | {', '.join(signals)} | {row.get('license') or 'unclear'} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation Boundary",
            "",
            "A successful public workflow is evidence that one visible run passed, not proof that every commit, platform, feature, or security property works. A reachable homepage is availability evidence, not a product-quality endorsement. Run unfamiliar code only in an isolated environment after source and dependency review.",
            "",
        ]
    )
    return "\n".join(lines)


def render_blueprints(snapshot: dict[str, Any]) -> str:
    lines = [
        "# Clean-Room Adaptation Blueprints",
        "",
        "These notes convert public architecture signals into original portfolio directions. They are not instructions to clone, rebrand, or imitate any repository.",
        "",
    ]
    for row in snapshot["repositories"]:
        blueprint = clean_room_blueprint(row)
        lines.extend(
            [
                f"## {row['rank']}. {row['full_name']}",
                "",
                f"- **Source evidence:** [{row['stars']} stars; score {row['evidence_score']}]({row['url']})",
                f"- **Inspect:** {blueprint['inspect']}",
                f"- **Original direction:** {blueprint['adaptation']}",
                f"- **Boundary:** {blueprint['boundary']}",
                "",
            ]
        )
    return "\n".join(lines)


def render_trend_brief(snapshot: dict[str, Any]) -> str:
    summary = _summary(snapshot)
    theme_lines = [
        f"- **{THEME_LABELS.get(theme, theme)}:** {count} selected repositories"
        for theme, count in sorted(summary["themes"].items())
    ]
    return "\n".join(
        [
            "# Portfolio Trend Brief: July 2026",
            "",
            "## Decision",
            "",
            "The strongest coherent portfolio narrative is: **building systems that make AI agents inspectable, secure, and verifiable**.",
            "",
            "## Evidence Mix",
            "",
            *theme_lines,
            "",
            "The catalogue intentionally uses a narrow 100-500-star band. It surfaces credible emerging projects without allowing the largest incumbents to dominate the analysis.",
            "",
            "## Build Priorities",
            "",
            "1. Upgrade this radar into a reproducible evidence product with explicit uncertainty.",
            "2. Build a static Agent Skill and MCP supply-chain auditor that never executes scanned code.",
            "3. Build a synthetic legal-citation verification benchmark focused on traceability and abstention.",
            "",
            "## Portfolio Fit",
            "",
            "These projects extend Kartik Mishra's existing AI evaluation, Python automation, QA, browser-task, red-team, and enterprise workflow portfolio. They avoid another generic chatbot, another thin repository list, or another overlapping workflow console.",
            "",
            "## Research Boundary",
            "",
            "GitHub facts are captured from public API evidence. LinkedIn, YouTube, Reddit, Hacker News, and other public discussions informed theme selection, not repository verification. No stars, forks, usage, or external participation were manufactured.",
            "",
        ]
    )


def render_selection_matrix() -> str:
    return """# Portfolio Selection Matrix

| Project | Distinct portfolio gap | Recruiter proof | Primary risk control |
|---|---|---|---|
| `github-ai-repo-radar` | Reproducible ecosystem research | Public API collection, evidence scoring, 100-repo dataset, interactive report | No execution of unknown code; uncertainty is explicit |
| `agent-skill-supply-chain-auditor` | Agent Skill and MCP supply-chain security | Static rules, SARIF, SBOM, permission graph, measured fixture benchmark | Static-only scanner with redaction and bounded inputs |
| `legal-citation-verification-lab` | Domain evaluation with high traceability | Deterministic citation/quote/support checks, mutation suite, failure metrics | Fully synthetic corpus; not legal advice |

## Why These Three

The existing portfolio already contains broad AI evaluation, red-team, annotation, browser, automation, and enterprise workflow projects. These three form one defensible sequence: **discover evidence, inspect agent artifacts, verify domain outputs**. Each repository has a different user, data model, and technical centre of gravity.
"""


def build_outputs(snapshot_path: Path, root: Path) -> None:
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    problems = validate_snapshot(snapshot, expected_count=100)
    if problems:
        raise ValueError("invalid snapshot:\n- " + "\n- ".join(problems))

    outputs = {
        root / "reports" / "TOP_100_REPOSITORY_RADAR.md": render_top_100(snapshot),
        root / "reports" / "ADAPTATION_BLUEPRINTS.md": render_blueprints(snapshot),
        root / "reports" / "TREND_BRIEF_2026-07-27.md": render_trend_brief(snapshot),
        root / "docs" / "SELECTION_MATRIX.md": render_selection_matrix(),
        root / "site" / "data.js": "window.RADAR_DATA = " + json.dumps(snapshot, separators=(",", ":")) + ";\n",
    }
    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.rstrip() + "\n", encoding="utf-8")
