#!/usr/bin/env python3
"""Tests for GitHub API endpoints using real API calls."""
from __future__ import annotations

import shutil
import subprocess

import pytest

from find_stale_soma_inits.api import get_repo_info
from find_stale_soma_inits.api_compare import compare_commits
from find_stale_soma_inits.auth import retrieve_token
from find_stale_soma_inits.error_tracker import ErrorThresholdTracker
from find_stale_soma_inits.session import create_session

HAS_PASS = shutil.which("pass") is not None


def _pass_entry_exists() -> bool:
    """Check if the expected pass entry is available."""
    if not HAS_PASS:
        return False
    result = subprocess.run(
        ["pass", "ls", "github.com/fgpat/public-repos-only"],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    return result.returncode == 0


PASS_ENTRY_EXISTS = _pass_entry_exists()
SKIP_MSG = "pass entry not available"

_VALID_STATUSES = {
    "pinned_sha_is_behind_tip_of_default_branch",
    "pinned_sha_is_tip_of_default_branch",
    "pinned_sha_is_ahead_of_tip_of_default_branch",
    "default_branch_advanced_past_pinned_ref_branch_point",
}


@pytest.fixture()
def api_deps() -> tuple[object, ErrorThresholdTracker]:
    """Create session and tracker for API tests."""
    token = retrieve_token()
    session, _urls = create_session(token, "/tmp/test-emacs-dir")
    return session, ErrorThresholdTracker()


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_get_repo_info_returns_default_branch(
    api_deps: tuple[object, ErrorThresholdTracker],
) -> None:
    """get_repo_info returns a non-empty string for default_branch."""
    session, tracker = api_deps
    branch = get_repo_info(session, "emacs-packages", "elpaca", quiet=True, tracker=tracker)
    assert isinstance(branch, str)
    assert len(branch) > 0


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_compare_commits_returns_valid_status(
    api_deps: tuple[object, ErrorThresholdTracker],
) -> None:
    """compare_commits returns a translated status from the valid set."""
    session, tracker = api_deps
    branch = get_repo_info(session, "emacs-packages", "elpaca", quiet=True, tracker=tracker)
    result = compare_commits(
        session, "emacs-packages", "elpaca",
        "5543a4f0019edefe9d7f6697d551276d1ed2b28c",
        branch, quiet=True, tracker=tracker,
    )
    assert result["status"] in _VALID_STATUSES
    assert isinstance(result["ahead_by"], int)
    assert isinstance(result["behind_by"], int)
    assert isinstance(result["merge_base_sha"], str)
    assert len(result["merge_base_sha"]) == 40
