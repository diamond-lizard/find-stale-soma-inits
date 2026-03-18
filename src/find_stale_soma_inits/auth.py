#!/usr/bin/env python3
"""Token retrieval, validation, and request authentication."""
from __future__ import annotations

import subprocess
import sys
from typing import TYPE_CHECKING
from urllib.parse import urlparse

from requests.auth import AuthBase

if TYPE_CHECKING:
    from requests.models import PreparedRequest


def retrieve_token() -> str:
    """Retrieve the GitHub token from pass.

    Invokes 'pass github.com/fgpat/public-repos-only' with shell=False.
    Returns the first line of stdout as the token.
    On failure, prints a descriptive error to stderr and exits with code 1.
    """
    cmd = ["pass", "github.com/fgpat/public-repos-only"]
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    except subprocess.TimeoutExpired:
        print("Error: 'pass' command timed out after 60 seconds.", file=sys.stderr)
        sys.exit(1)
    if result.returncode != 0:
        stderr_msg = result.stderr.strip()
        print(
            f"Error: 'pass' exited with code {result.returncode}: {stderr_msg}",
            file=sys.stderr,
        )
        sys.exit(1)
    return result.stdout.split("\n", maxsplit=1)[0]


def validate_token(token: str) -> None:
    """Validate the token is non-empty and contains only printable ASCII.

    Printable ASCII is codes 32-126 inclusive.
    On failure, prints a descriptive error to stderr and exits with code 1.

    Input: token string to validate.
    Output: None on success; exits on failure.
    """
    if not token:
        print(
            "Error: GitHub token is empty. Check your pass configuration.",
            file=sys.stderr,
        )
        sys.exit(1)
    if not all(32 <= ord(c) <= 126 for c in token):
        print(
            "Error: GitHub token contains non-printable characters."
            " The token may be misconfigured.",
            file=sys.stderr,
        )
        sys.exit(1)


class GitHubAuth(AuthBase):
    """Inject Authorization header only for api.github.com requests.

    The token is never logged, included in error messages, or cached.
    """

    def __init__(self, token: str) -> None:
        """Initialize with the GitHub token."""
        self._token = token

    def __call__(self, r: PreparedRequest) -> PreparedRequest:
        """Set Authorization header if request targets api.github.com.

        Input: A PreparedRequest about to be sent.
        Output: The same PreparedRequest, possibly with Authorization set.
        """
        if r.url is None:
            return r
        hostname = urlparse(r.url).hostname or ""
        if hostname.lower() == "api.github.com":
            r.headers["Authorization"] = f"Bearer {self._token}"
        return r
