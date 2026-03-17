#!/usr/bin/env python3
"""Custom exception classes for find-stale-soma-inits."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import requests


class SkipRepo(Exception):  # noqa: N818
    """Raised when a repo should be skipped from API checking.

    Attributes:
        reason: Why the repo is being skipped.
        is_warning: True for missing :ref or :host (REQ-3200/REQ-3300).
    """

    def __init__(self, reason: str, *, is_warning: bool) -> None:
        """Initialize with reason and warning flag."""
        super().__init__(reason)
        self.reason = reason
        self.is_warning = is_warning


class ValidationError(Exception):
    """Raised when an OWNER/REPO string fails validation.

    Attributes:
        repo: The raw invalid OWNER/REPO string.
        init_file: The init file being processed.
        message: Descriptive error message.
    """

    def __init__(self, repo: str, init_file: str, message: str) -> None:
        """Initialize with repo string, init file, and message."""
        super().__init__(message)
        self.repo = repo
        self.init_file = init_file
        self.message = message


class FileProcessingError(Exception):
    """Raised for file-level failures during init file processing.

    Attributes:
        init_file: The init file that caused the error.
        message: Descriptive error message.
    """

    def __init__(self, init_file: str, message: str) -> None:
        """Initialize with init file name and message."""
        super().__init__(message)
        self.init_file = init_file
        self.message = message


class APIError(Exception):
    """Raised for API/network failures after retries are exhausted.

    Attributes:
        message: Descriptive error message.
        host: The API host that failed.
    """

    def __init__(self, message: str, host: str) -> None:
        """Initialize with message and host."""
        super().__init__(message)
        self.message = message
        self.host = host


class RateLimited(Exception):  # noqa: N818
    """Raised when a rate-limited response is detected.

    Caught by tenacity for retry; never propagates to the processing loop.

    Attributes:
        response: The raw requests.Response with rate limit headers.
    """

    def __init__(self, response: requests.Response) -> None:
        """Initialize with the rate-limited response."""
        super().__init__("Rate limited")
        self.response = response


class AbortRun(Exception):  # noqa: N818
    """Raised to abort the run and write partial results.

    Attributes:
        reason: Why the run is being aborted.
    """

    def __init__(self, reason: str) -> None:
        """Initialize with abort reason."""
        super().__init__(reason)
        self.reason = reason
