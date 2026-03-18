#!/usr/bin/env python3
"""Tests for authentication: token retrieval, validation, and AuthBase."""
from __future__ import annotations

import shutil
import subprocess
from unittest.mock import patch

import pytest
from requests import Request

from find_stale_soma_inits.auth import GitHubAuth, retrieve_token, validate_token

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

@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason="pass entry not available")
def test_retrieve_token_real() -> None:
    """Real pass call returns a non-empty token."""
    token = retrieve_token()
    assert token
    assert all(32 <= ord(c) <= 126 for c in token)


def test_retrieve_token_failure() -> None:
    """Non-zero exit code prints stderr and exits."""
    fake = subprocess.CompletedProcess(
        args=["pass"], returncode=1, stdout="", stderr="gpg: decryption failed"
    )
    with patch("find_stale_soma_inits.auth.subprocess.run", return_value=fake):
        with pytest.raises(SystemExit) as exc_info:
            retrieve_token()
        assert exc_info.value.code == 1


def test_retrieve_token_timeout() -> None:
    """Timeout prints error and exits."""
    with patch(
        "find_stale_soma_inits.auth.subprocess.run",
        side_effect=subprocess.TimeoutExpired(cmd=["pass"], timeout=60),
    ):
        with pytest.raises(SystemExit) as exc_info:
            retrieve_token()
        assert exc_info.value.code == 1


def test_validate_token_valid() -> None:
    """Token with printable ASCII passes."""
    validate_token("ghp_abc123XYZ")


def test_validate_token_empty() -> None:
    """Empty token exits with code 1."""
    with pytest.raises(SystemExit) as exc_info:
        validate_token("")
    assert exc_info.value.code == 1


def test_validate_token_non_printable() -> None:
    """Token with non-printable characters exits with code 1."""
    with pytest.raises(SystemExit) as exc_info:
        validate_token("token\x00bad")
    assert exc_info.value.code == 1


def test_validate_token_printable_boundary() -> None:
    """Token with chars at boundaries of printable range passes."""
    validate_token(" ~")


def test_auth_sets_header_for_github() -> None:
    """AuthBase sets Authorization for api.github.com."""
    auth = GitHubAuth("test-token")
    req = Request("GET", "https://api.github.com/repos/o/r").prepare()
    authed = auth(req)
    assert authed.headers["Authorization"] == "Bearer test-token"


def test_auth_skips_header_for_other_host() -> None:
    """AuthBase does NOT set Authorization for non-GitHub host."""
    auth = GitHubAuth("test-token")
    req = Request("GET", "https://example.com/api").prepare()
    authed = auth(req)
    assert "Authorization" not in authed.headers
