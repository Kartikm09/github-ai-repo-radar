# Test Report

Date: 2026-07-27  
Environment: macOS, Python 3.12.13

## Dataset Verification

| Check | Result |
|---|---:|
| Documented search queries | 25 |
| Relevant unique candidates discovered | 898 |
| Candidates receiving deeper public verification | 260 |
| Final selected repositories | 100 |
| Star range | 100-500 inclusive |
| Strong public-evidence tier | 66 |
| Substantiated public-evidence tier | 34 |
| Latest visible CI success | 71 |
| Published release observed | 66 |
| Root-level test evidence | 50 |
| Reachable project page | 73 |
| Declared permissive license | 74 |
| Discovery/verification failures | 0 |

The theme mix is 42 agent-engineering, 28 evaluation/security, 20 low-code automation, and 10 legal-AI repositories. Legal classification has regression coverage for the `law` versus `claw` boundary.

## Quality Gates

| Gate | Result |
|---|---|
| Unit/integration tests | 25 passed |
| Python compilation | Passed |
| Snapshot schema and invariant validation | Passed |
| JSON parse validation | Passed |
| JavaScript syntax | Passed |
| Dashboard load | 100 rows rendered |
| Legal-AI filter | 10 rows rendered |
| Evidence detail dialog | Opened with verification boundary visible |
| Secret-pattern scan | No high-confidence matches |
| Docker | Not applicable; this read-only standard-library pipeline does not require a container |

## Commands

```bash
make verify
python3 -m json.tool data/top_100_repositories.json
node --check site/app.js
python3 -m http.server 8877 --bind 127.0.0.1 --directory site
```

## Interpretation Boundary

No discovered repository was cloned or executed. The checks establish public metadata and endpoint evidence only. They do not prove security, correctness, installation success, or production readiness of any third-party project.
