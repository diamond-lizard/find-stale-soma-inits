#!/usr/bin/env python3
"""GitHub API endpoint functions for repo info and commit comparison."""
from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import quote

if TYPE_CHECKING:
    from requests_cache import CachedSession

    from find_stale_soma_inits.error_tracker import ErrorThresholdTracker

from find_stale_soma_inits.api_request import request_with_5xx_retry
from find_stale_soma_inits.errors import require_field

_HOST = "api.github.com"
_BASE = f"https://{_HOST}/repos"


def _repo_url(owner: str, repo: str) -> str:
    """Build the base API URL for a repo endpoint.

    Input: owner - repo owner; repo - repo name.
    Output: URL-encoded API URL string.
    """
    return f"{_BASE}/{quote(owner, safe='')}/{quote(repo, safe='')}"


def get_repo_info(
    session: CachedSession,
    owner: str,
    repo: str,
    quiet: bool,
    tracker: ErrorThresholdTracker,
) -> str:
    """Get repository info and return the default branch name.

    Calls GET /repos/{owner}/{repo}.

    Input: session - configured CachedSession; owner - repo owner;
           repo - repo name; quiet - suppress notifications;
           tracker - error threshold tracker.
    Output: default branch name string.
    """
    url = _repo_url(owner, repo)
    data = request_with_5xx_retry(session, url, quiet, tracker)
    return str(require_field(data, "default_branch", _HOST))
