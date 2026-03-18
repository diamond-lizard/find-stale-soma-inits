#!/usr/bin/env python3
"""Tests for progress messages, counters, and summary output."""
from __future__ import annotations

import sys
from io import StringIO

from find_stale_soma_inits.progress import Counters, make_counters
from find_stale_soma_inits.progress_messages import (
    emit_checking,
    emit_skipping,
    emit_validation_error,
)


def test_make_counters_all_zero() -> None:
    """make_counters returns all zeroed-out counters."""
    c = make_counters()
    for value in c.values():
        assert value == 0


def test_counters_has_expected_keys() -> None:
    """Counters has all required keys."""
    c = make_counters()
    expected = {
        "soma_init_entries", "total_repos", "repos_with_refs",
        "checked", "stale", "up_to_date", "skipped",
        "warnings", "errors",
    }
    assert set(c.keys()) == expected


def _capture_stderr(func: object, *args: object, **kwargs: object) -> str:
    """Capture stderr output from a function call."""
    old = sys.stderr
    sys.stderr = StringIO()
    try:
        func(*args, **kwargs)  # type: ignore[operator]
        return sys.stderr.getvalue()
    finally:
        sys.stderr = old


def test_emit_checking_prints_message() -> None:
    """emit_checking prints the expected format to stderr."""
    output = _capture_stderr(
        emit_checking, "owner/repo", "soma-foo-init.el", quiet=False,
    )
    assert "Checking owner/repo for soma-foo-init.el..." in output


def test_emit_checking_quiet_suppresses() -> None:
    """emit_checking prints nothing when quiet is True."""
    output = _capture_stderr(
        emit_checking, "owner/repo", "soma-foo-init.el", quiet=True,
    )
    assert output == ""


def test_emit_skipping_prints_message() -> None:
    """emit_skipping prints the expected format to stderr."""
    output = _capture_stderr(
        emit_skipping, "o/r", "init.el", "non-GitHub host", quiet=False,
    )
    assert "Skipping o/r for init.el (non-GitHub host)..." in output


def test_emit_validation_error_prints_message() -> None:
    """emit_validation_error prints the expected format to stderr."""
    output = _capture_stderr(
        emit_validation_error, "bad//repo", "soma-x.el", "invalid", quiet=False,
    )
    assert "Invalid repo 'bad//repo' in soma-x.el: invalid" in output

