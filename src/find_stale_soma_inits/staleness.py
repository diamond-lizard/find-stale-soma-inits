#!/usr/bin/env python3
"""Core staleness-checking logic for pinned commits.

Determines whether a pinned commit is behind the default branch,
handling both the default-branch case and the feature-branch
(diverged) case.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from requests_cache import CachedSession

    from find_stale_soma_inits.error_tracker import ErrorThresholdTracker

from find_stale_soma_inits.api import get_repo_info
from find_stale_soma_inits.api_compare import compare_commits

_STALE_STATUSES = frozenset({
    "pinned_sha_is_behind_tip_of_default_branch",
    "default_branch_advanced_past_pinned_ref_branch_point",
})


def check_staleness(
    session: CachedSession,
    owner: str,
    repo: str,
    pinned_sha: str,
    quiet: bool,
    tracker: ErrorThresholdTracker,
) -> bool:
    """Determine whether a pinned commit is behind the default branch.

    Calls get-repo-info to obtain the default branch name, then
    compare-commits with the pinned SHA as base and the default
    branch as head. Interprets the translated status to decide
    staleness.

    Input: session - configured CachedSession; owner - repo owner;
           repo - repo name; pinned_sha - the pinned :ref SHA;
           quiet - suppress notifications; tracker - error tracker.
    Output: True if the pinned commit is stale (behind), False otherwise.
    Raises: APIError if either API call fails (not caught here).
    """
    default_branch = get_repo_info(
        session, owner, repo, quiet, tracker,
    )
    result = compare_commits(
        session, owner, repo, pinned_sha,
        default_branch, quiet, tracker,
    )
    return result["status"] in _STALE_STATUSES
