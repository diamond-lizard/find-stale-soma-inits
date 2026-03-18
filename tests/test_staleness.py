#!/usr/bin/env python3
"""Tests for staleness check logic using real API calls."""
from __future__ import annotations

import shutil
import subprocess

import pytest

from find_stale_soma_inits.api import get_repo_info
from find_stale_soma_inits.api_request import request_with_5xx_retry
from find_stale_soma_inits.auth import retrieve_token
from find_stale_soma_inits.error_tracker import ErrorThresholdTracker
from find_stale_soma_inits.session import create_session
from find_stale_soma_inits.staleness import check_staleness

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

_OWNER = "emacs-packages"
_REPO = "elpaca"
_OLD_SHA = "5543a4f0019edefe9d7f6697d551276d1ed2b28c"


@pytest.fixture()
def api_session() -> tuple[object, ErrorThresholdTracker]:
    """Create session and tracker for staleness tests."""
    token = retrieve_token()
    session, _urls = create_session(token, "/tmp/test-emacs-dir")
    return session, ErrorThresholdTracker()


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_stale_sha_reports_behind(
    api_session: tuple[object, ErrorThresholdTracker],
) -> None:
    """A known old SHA on the default branch is reported as stale."""
    session, tracker = api_session
    is_stale = check_staleness(
        session, _OWNER, _REPO, _OLD_SHA,
        quiet=True, tracker=tracker,
    )
    assert is_stale is True


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_tip_sha_reports_not_stale(
    api_session: tuple[object, ErrorThresholdTracker],
) -> None:
    """The current tip of the default branch is not stale."""
    session, tracker = api_session
    branch = get_repo_info(
        session, _OWNER, _REPO, quiet=True, tracker=tracker,
    )
    url = f"https://api.github.com/repos/{_OWNER}/{_REPO}/commits/{branch}"
    data = request_with_5xx_retry(session, url, True, tracker)
    tip_sha = str(data["sha"])
    is_stale = check_staleness(
        session, _OWNER, _REPO, tip_sha,
        quiet=True, tracker=tracker,
    )
    assert is_stale is False
