# GitHub AI Repository Radar

[![CI](https://github.com/Kartikm09/github-ai-repo-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/Kartikm09/github-ai-repo-radar/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-0b6b53.svg)](LICENSE)

An evidence-based radar for emerging AI agent, evaluation, legal AI, and automation repositories. It discovers public projects in a defined star/activity band, verifies observable signals, ranks 100 entries, and turns the evidence into clean-room portfolio directions.

> **Current snapshot:** 100 non-fork, non-archived repositories with 100-500 stars and a push on or after 2026-04-28. Third-party source code was not cloned or executed.

## What This Demonstrates

- Reproducible GitHub REST API research across 25 documented queries
- Explicit evidence scoring for activity, tests, Actions, releases, project pages, and licensing
- Balanced analysis across agent engineering, evaluation/security, low-code automation, and legal AI
- Safe open-source due diligence with uncertainty and reuse boundaries
- Generated JSON, CSV, Markdown, and an accessible interactive dashboard

## Evidence, Not Hype

The radar separates three ideas that are often blurred together:

| Claim | What this project verifies | What it does **not** claim |
|---|---|---|
| Repository is live | GitHub API and root contents responded | Every feature works |
| CI evidence exists | Latest visible Actions run and conclusion | Every branch/platform passes |
| Project page is reachable | HTTP response was successful during collection | Product quality or future uptime |
| License is declared | GitHub-reported SPDX identifier | Automatic permission to copy |

Unknown licensing is labelled `unknown_do_not_copy`. A public signal is supporting evidence, never a security guarantee.

## Architecture

```mermaid
flowchart LR
    Q[Versioned query catalogue] --> D[GitHub discovery]
    D --> F[Star, activity, fork and relevance filters]
    F --> V[Read-only public verification]
    V --> S[Deterministic evidence score]
    S --> B[Balanced selection]
    B --> J[JSON and CSV snapshot]
    J --> R[Markdown reports]
    J --> W[Static evidence dashboard]
```

## Dashboard

![AI Repository Evidence Radar dashboard](docs/screenshots/dashboard.png)

The dashboard reads the generated snapshot directly and provides working search, theme, evidence-tier, and license filters plus a per-repository evidence view.

## Quick Start

The checked-in snapshot and reports require no token:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build_reports.py
python3 -m http.server 8000 --directory site
```

Open `http://localhost:8000` for the dashboard.

Fresh discovery requires a read-only GitHub token in the environment:

```bash
export GITHUB_TOKEN="..."
python3 scripts/discover_repos.py --verify-pool 260
python3 scripts/build_reports.py
```

The token is sent only as a GitHub API authorization header. It is never written to the dataset or reports.

## Outputs

| Artifact | Purpose |
|---|---|
| [`data/top_100_repositories.json`](data/top_100_repositories.json) | Complete machine-readable snapshot and methodology |
| [`data/top_100_repositories.csv`](data/top_100_repositories.csv) | Spreadsheet-friendly evidence table |
| [`reports/TOP_100_REPOSITORY_RADAR.md`](reports/TOP_100_REPOSITORY_RADAR.md) | Link-ready ranked catalogue |
| [`reports/ADAPTATION_BLUEPRINTS.md`](reports/ADAPTATION_BLUEPRINTS.md) | Clean-room learning and originality boundaries for all 100 |
| [`reports/TREND_BRIEF_2026-07-27.md`](reports/TREND_BRIEF_2026-07-27.md) | Portfolio strategy derived from the snapshot |
| [`docs/SELECTION_MATRIX.md`](docs/SELECTION_MATRIX.md) | Why the three flagship builds fit the existing portfolio |
| [`docs/RESEARCH_NOTES_2026-07.md`](docs/RESEARCH_NOTES_2026-07.md) | Three-month trend provenance and source limitations |
| [`site/`](site/) | Filterable static dashboard generated from the same data |

## Evidence Score

The 0-100 score rewards recent activity, cross-query relevance, a declared license, README, root-level test evidence, visible Actions history, releases, a reachable project page, and modest community signals. It can deduct for unusually high issue load. Functional correctness remains unverified because unknown source is never executed.

See [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md) for weights, selection rules, and known measurement limits.

## Repository Structure

```text
data/                    query catalogue and generated datasets
docs/                    methodology, data dictionary, selection rationale
github_ai_repo_radar/    discovery, verification, scoring, reporting
reports/                 generated recruiter-facing research artifacts
scripts/                 discovery and report-build entry points
site/                    accessible static dashboard
tests/                   deterministic unit and integration tests
```

## Recruiter Walkthrough

1. Start with the dashboard and filter by theme or evidence tier.
2. Open an evidence detail to see strengths, review flags, and the verification boundary.
3. Review the generated top-100 catalogue and adaptation blueprints.
4. Inspect `verification.py` to see why public signals are not overstated.
5. Run the tests and report builder to reproduce the checked-in artifacts.

The exact main-session checks and current evidence counts are recorded in [TEST_REPORT.md](TEST_REPORT.md).

## Skills Demonstrated

Python automation, REST API integration, evidence modelling, AI ecosystem research, open-source due diligence, data validation, accessible frontend work, technical documentation, testing, CI/CD, and recruiter-oriented product thinking.

## Safety and Limitations

- Discovery is read-only and does not install, import, build, or execute third-party projects.
- GitHub stars are an attention signal, not a quality score.
- Root-level test detection can miss non-standard or nested test layouts.
- Public Actions status may be absent, stale, branch-specific, or unrelated to a release.
- Homepage checks record point-in-time reachability only.
- Repository metadata changes after generation; rerun discovery for a fresh snapshot.
- Research themes from public discussions informed the query design, but LinkedIn and YouTube engagement were not treated as repository verification.

## Independent Project Disclosure

This is an independently designed public proof-of-work project by Kartik Mishra. It is not client work, does not claim endorsement by the repositories listed, and does not manufacture stars, forks, users, reviews, or external contributions.

## License

The radar's original source code is MIT licensed. Third-party repositories retain their own licenses; inclusion in the dataset grants no reuse rights.
