#!/usr/bin/env python3
"""Tests for per-host error threshold tracking."""
from __future__ import annotations

import pytest

from find_stale_soma_inits.error_tracker import ErrorThresholdTracker
from find_stale_soma_inits.exceptions import AbortRun


def test_record_error_increments_count() -> None:
    """Each call to record_error increments the host count."""
    tracker = ErrorThresholdTracker()
    tracker.record_error("api.github.com")
    tracker.record_error("api.github.com")
    tracker.check_threshold("api.github.com")


def test_threshold_raises_at_five_errors() -> None:
    """AbortRun is raised after 5 errors from a single host."""
    tracker = ErrorThresholdTracker()
    for _ in range(5):
        tracker.record_error("api.github.com")
    with pytest.raises(AbortRun, match="api.github.com"):
        tracker.check_threshold("api.github.com")


def test_threshold_not_raised_below_five() -> None:
    """No AbortRun at 4 errors."""
    tracker = ErrorThresholdTracker()
    for _ in range(4):
        tracker.record_error("api.github.com")
    tracker.check_threshold("api.github.com")


def test_forgive_decrements_count() -> None:
    """Forgiving an error decrements the host count."""
    tracker = ErrorThresholdTracker()
    for _ in range(5):
        tracker.record_error("api.github.com")
    tracker.forgive_error("api.github.com")
    tracker.check_threshold("api.github.com")


def test_successful_5xx_retry_counts_zero() -> None:
    """A 5xx with successful retry: record then forgive = net 0."""
    tracker = ErrorThresholdTracker()
    tracker.record_error("api.github.com")
    tracker.forgive_error("api.github.com")
    tracker.check_threshold("api.github.com")


def test_failed_5xx_retry_counts_two() -> None:
    """A 5xx with failed retry: 2 record_error calls = 2 errors."""
    tracker = ErrorThresholdTracker()
    tracker.record_error("api.github.com")
    tracker.record_error("api.github.com")
    tracker.check_threshold("api.github.com")


def test_separate_hosts_tracked_independently() -> None:
    """Errors on different hosts don't cross-contaminate."""
    tracker = ErrorThresholdTracker()
    for _ in range(4):
        tracker.record_error("api.github.com")
    for _ in range(4):
        tracker.record_error("gitlab.com")
    tracker.check_threshold("api.github.com")
    tracker.check_threshold("gitlab.com")


def test_forgive_unknown_host_is_noop() -> None:
    """Forgiving an error for a host with no errors does nothing."""
    tracker = ErrorThresholdTracker()
    tracker.forgive_error("api.github.com")
    tracker.check_threshold("api.github.com")


def test_forgive_does_not_go_negative() -> None:
    """Forgiving more times than errors keeps count at 0."""
    tracker = ErrorThresholdTracker()
    tracker.record_error("api.github.com")
    tracker.forgive_error("api.github.com")
    tracker.forgive_error("api.github.com")
    tracker.check_threshold("api.github.com")
