from __future__ import annotations

import json
import os
import time
from http.client import RemoteDisconnected
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class GitHubApiError(RuntimeError):
    """Raised when GitHub returns a response the scanner cannot safely use."""


class GitHubClient:
    """Small read-only GitHub REST client with explicit authentication handling."""

    def __init__(
        self,
        token: str | None = None,
        timeout: float = 20.0,
        max_retries: int = 2,
        retry_delay: float = 0.25,
    ) -> None:
        self.token = token or os.getenv("GITHUB_TOKEN")
        self.timeout = timeout
        self.max_retries = max(0, max_retries)
        self.retry_delay = max(0.0, retry_delay)

    def get_json(
        self,
        path: str,
        params: dict[str, str | int] | None = None,
        *,
        allow_not_found: bool = False,
    ) -> Any:
        url = path if path.startswith("https://") else f"https://api.github.com{path}"
        if params:
            url = f"{url}?{urlencode(params)}"
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "github-ai-repo-radar/0.2",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        request = Request(url, headers=headers, method="GET")
        for attempt in range(self.max_retries + 1):
            try:
                with urlopen(request, timeout=self.timeout) as response:
                    return json.loads(response.read().decode("utf-8"))
            except HTTPError as exc:
                if allow_not_found and exc.code == 404:
                    return None
                transient = exc.code == 429 or exc.code >= 500
                if transient and attempt < self.max_retries:
                    time.sleep(self.retry_delay * (attempt + 1))
                    continue
                detail = exc.read().decode("utf-8", errors="replace")[:500]
                raise GitHubApiError(
                    f"GitHub GET {path} failed with HTTP {exc.code}: {detail}"
                ) from exc
            except (RemoteDisconnected, URLError, TimeoutError, OSError) as exc:
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay * (attempt + 1))
                    continue
                raise GitHubApiError(
                    f"GitHub GET {path} failed after {self.max_retries + 1} attempts: "
                    f"{type(exc).__name__}"
                ) from exc
        raise GitHubApiError(f"GitHub GET {path} failed unexpectedly")
