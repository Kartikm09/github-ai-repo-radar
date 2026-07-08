        # github-ai-repo-radar

        Scores AI/tooling repositories with a practical `try_now`, `watch`, or `avoid_for_now` decision.

        ## Why This Exists

        The July 2026 GitHub AI tools roundup highlighted a useful pattern: the best
        open-source AI repos are not just demos. They become infrastructure when they
        are testable, local-first, agent-friendly, and honest about risk. This repo
        turns that lesson into an original, runnable portfolio artifact.

        ## Features

        - Repo scoring from public metadata and reviewer notes.
- Risk flags for missing license, stale activity, high issue load, and account/API requirements.
- Markdown decision briefs for recruiter-friendly proof artifacts.
- Synthetic sample dataset based on public repo-health fields.
- Unit tests for score and decision behavior.

        ## Quick Start

        ```bash
        python -m unittest discover -s tests
        python scripts/score_repos.py data/video_repo_sample.json
        ```

        ## Repository Structure

        ```text
        github-ai-repo-radar/
          README.md
          LINKEDIN_DESCRIPTION.md
          docs/
          data/
          examples/
          scripts/
          tests/
          github_ai_repo_radar/
        ```

        ## Safety Boundary

        This repo uses synthetic or public example data. It does not connect to private
        accounts, scrape logged-in pages, send messages, publish content, trade assets,
        or ask for credentials. Any real-world integration should be approval-gated.

        ## Skills Demonstrated

        - Open-source due diligence
- AI evaluation
- Python automation
- Risk scoring
- Technical documentation

        ## Recruiter Summary

        A compact proof-of-work repo showing that I can convert AI tool research into
        practical automation, evaluation rubrics, safe agent design, and testable Python.
