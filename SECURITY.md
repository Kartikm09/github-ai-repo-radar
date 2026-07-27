# Security Policy

## Supported Version

Security fixes target the current `main` branch.

## Trust Boundary

Discovery uses authenticated read-only GitHub REST requests. The radar does not clone, import, install, build, or execute selected repositories. Homepage probes use bounded HTTP requests but should still be run from an environment where outbound traffic is acceptable.

Tokens must be supplied through `GITHUB_TOKEN`; never place them in command history, datasets, screenshots, reports, or commits. Generated output intentionally excludes authorization headers and local machine paths.

## Reporting

Report a vulnerability through GitHub's private security-advisory feature. Do not include live credentials or private third-party data in an issue.
