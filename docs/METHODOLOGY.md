# Methodology

## Research Question

Which emerging public repositories provide useful, current architecture signals for an AI evaluation and automation portfolio without relying only on headline popularity?

## Inclusion Rules

- GitHub repository is not archived and is not a fork.
- Snapshot star count is between 100 and 500 inclusive.
- Repository was pushed on or after 2026-04-28.
- Name, description, topics, or repeated query matches indicate relevance.
- GitHub API exposes a root README.
- At least one stronger public signal exists: root test directory, visible Actions run, published release, or reachable project page.

The query catalogue is versioned in `data/search_queries.json`. Discovery results are deduplicated by case-insensitive `owner/name`.

## Evidence Score

| Signal | Maximum contribution |
|---|---:|
| Recency | 20 |
| Cross-query matches | 12 |
| Direct metadata relevance | 8 |
| License posture | 12 |
| README | 10 |
| Root-level tests | 10 |
| Visible GitHub Actions history | 10 |
| Latest visible Actions success | 8 |
| Published release | 8 |
| Reachable project page | 5 |
| Community signals | 8 |

Scores are capped at 100. A large open-issue load can deduct five points. Functional correctness and security are deliberately absent because this project does not execute third-party code.

## Evidence Tiers

- `strong_public_evidence`: latest visible CI conclusion is successful and at least two operational signals are present.
- `substantiated_public_evidence`: at least one operational signal is present.
- `metadata_only`: no operational signal; these entries are excluded from the final 100.

## Balanced Selection

The final catalogue reserves meaningful coverage for agent engineering, evaluation/security, low-code automation, and legal AI, then globally reranks selected entries by evidence. Ecosystem-only lists are capped. Legal classification requires direct legal/law/contract/court/regulation/patent/judgment language in repository metadata; citation tooling without legal metadata is treated as transferable evaluation infrastructure, not legal software.

## Ethical Reverse Engineering

The adaptation report uses public evidence to identify general engineering questions: permission models, evaluation taxonomies, provenance, retries, and observability. It does not reproduce branding, prose, interfaces, fixtures, or source code. Unknown licenses are marked do-not-copy. Even permissive code requires attribution and a project-specific review before reuse.

## Known Measurement Error

- Tests may exist outside common root folder names.
- Actions runs can describe docs or release jobs rather than complete product tests.
- GitHub's detected license can differ from project-specific exceptions.
- A reachable page can still be incomplete or unusable.
- Search recall is bounded by the documented query set and API limits.
- Star counts, pages, CI, and releases can change immediately after collection.
