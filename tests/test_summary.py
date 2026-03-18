#!/usr/bin/env python3
"""Tests for summary output."""
from __future__ import annotations

import sys
from io import StringIO

from find_stale_soma_inits.progress import Counters, make_counters
from find_stale_soma_inits.summary import print_summary


def _capture_stderr(func: object, *args: object, **kwargs: object) -> str:
    """Capture stderr output from a function call."""
    old = sys.stderr
    sys.stderr = StringIO()
    try:
        func(*args, **kwargs)  # type: ignore[operator]
        return sys.stderr.getvalue()
    finally:
        sys.stderr = old


def test_summary_correct_values() -> None:
    """Summary displays correct counter values."""
    c: Counters = make_counters()
    c["soma_init_entries"] = 10
    c["total_repos"] = 12
    c["repos_with_refs"] = 8
    c["checked"] = 6
    c["stale"] = 2
    c["up_to_date"] = 4
    c["skipped"] = 3
    c["warnings"] = 1
    c["errors"] = 3
    output = _capture_stderr(print_summary, c, quiet=False)
    assert "Entries in soma-inits: 10" in output
    assert "Total repos:           12" in output
    assert "Stale:               2" in output
    assert "Up to date:          4" in output
    assert "Errors:                3" in output


def test_summary_quiet_no_output() -> None:
    """Summary prints nothing when quiet is True."""
    c = make_counters()
    output = _capture_stderr(print_summary, c, quiet=True)
    assert output == ""
