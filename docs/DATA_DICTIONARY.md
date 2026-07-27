# Data Dictionary

| Field | Meaning |
|---|---|
| `rank` | Global evidence rank within this generated snapshot |
| `full_name` | GitHub `owner/repository` identifier |
| `stars`, `forks`, `open_issues` | Point-in-time GitHub counts |
| `matched_searches` | Query identifiers that returned the repository |
| `theme_relevance` | Metadata-only keyword score by research theme |
| `portfolio_theme` | Theme assigned during quota-aware selection |
| `license_posture` | Conservative reuse-review category derived from SPDX metadata |
| `has_tests` | Common root test directory observed |
| `has_ci` | At least one visible GitHub Actions run observed |
| `latest_ci_conclusion` | Conclusion of the latest visible Actions run |
| `has_release` | Latest GitHub release endpoint returned a release |
| `homepage_reachable` | Project page returned HTTP 2xx/3xx during collection |
| `verification_tier` | Strength class for public operational signals |
| `evidence_score` | Deterministic 0-100 public-evidence score |
| `strengths`, `risks` | Human-readable explanations generated from observed fields |
| `verification_scope` | Explicit boundary on what was and was not checked |
