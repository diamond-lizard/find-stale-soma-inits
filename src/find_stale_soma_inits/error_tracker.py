#!/usr/bin/env python3
"""Per-host error threshold tracking for API failures."""
from __future__ import annotations

from find_stale_soma_inits.exceptions import AbortRun

_ERROR_THRESHOLD = 5


class ErrorThresholdTracker:
    """Track per-host error counts and abort when threshold exceeded.

    Each failure increments the count. A successful 5xx retry forgives
    the original error (net 0). Raises AbortRun at 5 errors per host.
    """

    def __init__(self) -> None:
        """Initialize with empty error counts."""
        self._counts: dict[str, int] = {}

    def record_error(self, host: str) -> None:
        """Increment the error count for a host.

        Input: host - the API host that returned an error.
        Output: None.
        """
        self._counts[host] = self._counts.get(host, 0) + 1

    def forgive_error(self, host: str) -> None:
        """Decrement the error count after a successful 5xx retry.

        Input: host - the API host whose retry succeeded.
        Output: None.
        """
        if host in self._counts and self._counts[host] > 0:
            self._counts[host] -= 1

    def check_threshold(self, host: str) -> None:
        """Raise AbortRun if a host has reached the error threshold.

        Input: host - the API host to check.
        Output: None. Raises AbortRun if threshold exceeded.
        """
        count = self._counts.get(host, 0)
        if count >= _ERROR_THRESHOLD:
            raise AbortRun(
                f"Error threshold exceeded for {host}:"
                f" {count} errors"
            )
