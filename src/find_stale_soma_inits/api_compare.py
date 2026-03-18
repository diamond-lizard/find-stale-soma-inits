#!/usr/bin/env python3
"""GitHub API compare-commits endpoint implementation."""
from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import quote

if TYPE_CHECKING:
    from requests_cache import CachedSession

    from find_stale_soma_inits.error_tracker import ErrorThresholdTracker

from find_stale_soma_inits.api import _repo_url
from find_stale_soma_inits.api_request import request_with_5xx_retry
from find_stale_soma_inits.errors import require_field
from find_stale_soma_inits.exceptions import APIError
from find_stale_soma_inits.types import CompareResult

_HOST = "api.github.com"

_STATUS_MAP: dict[str, str] = {
    "ahead": "pinned_sha_is_behind_tip_of_default_branch",
    "identical": "pinned_sha_is_tip_of_default_branch",
    "behind": "pinned_sha_is_ahead_of_tip_of_default_branch",
    "diverged": "default_branch_advanced_past_pinned_ref_branch_point",
}


def _translate_status(raw: str) -> str:
    """Translate a raw GitHub compare status to an internal name.

    Input: raw - one of 'ahead', 'identical', 'behind', 'diverged'.
    Output: descriptive internal status name.
    Raises APIError for unknown status values.
    """
    result = _STATUS_MAP.get(raw)
    if result is None:
        raise APIError(f"Unknown compare status: {raw}", host=_HOST)
    return result



def _require_int(data: dict[str, object], field: str) -> int:
    """Extract a required integer field from an API response.

    Input: data - parsed JSON; field - expected key.
    Output: the integer value.
    Raises APIError if missing or not an int.
    """
    val = require_field(data, field, _HOST)
    if not isinstance(val, int):
        raise APIError(f"Expected int for '{field}', got {type(val).__name__}", host=_HOST)
    return val

def _extract_merge_base(data: dict[str, object]) -> dict[str, object]:
    """Extract and validate merge_base_commit from compare response.

    Input: data - parsed JSON from compare API.
    Output: the merge_base_commit dict.
    Raises APIError if missing or wrong type.
    """
    merge_base = require_field(data, "merge_base_commit", _HOST)
    if not isinstance(merge_base, dict):
        raise APIError("merge_base_commit is not an object", host=_HOST)
    return merge_base


def compare_commits(
    session: CachedSession,
    owner: str,
    repo: str,
    pinned_sha: str,
    default_branch: str,
    quiet: bool,
    tracker: ErrorThresholdTracker,
) -> CompareResult:
    """Compare a pinned SHA against the default branch tip.

    Calls GET /repos/{owner}/{repo}/compare/{base}...{head}
    where base is the pinned SHA and head is the default branch.

    Input: session, owner, repo, pinned_sha, default_branch,
           quiet flag, error tracker.
    Output: CompareResult with translated status and commit counts.
    """
    base = quote(pinned_sha, safe="")
    head = quote(default_branch, safe="")
    url = f"{_repo_url(owner, repo)}/compare/{base}...{head}"
    data = request_with_5xx_retry(session, url, quiet, tracker)
    raw_status = str(require_field(data, "status", _HOST))
    merge_base = _extract_merge_base(data)
    return CompareResult(
        status=_translate_status(raw_status),
        ahead_by=_require_int(data, "ahead_by"),
        behind_by=_require_int(data, "behind_by"),
        merge_base_sha=str(require_field(merge_base, "sha", _HOST)),
    )
