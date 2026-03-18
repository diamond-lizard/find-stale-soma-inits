#!/usr/bin/env python3
"""Progress messages and counter tracking during repo processing.

Emits per-repo progress messages to stderr and maintains counters
for the summary. All output is suppressed when quiet mode is active.
"""
from __future__ import annotations

from typing import TypedDict


class Counters(TypedDict):
    """Accumulated counters for the processing summary."""

    soma_init_entries: int
    total_repos: int
    repos_with_refs: int
    checked: int
    stale: int
    up_to_date: int
    skipped: int
    warnings: int
    errors: int


def make_counters() -> Counters:
    """Create a zeroed-out counters dict.

    Output: Counters with all values set to 0.
    """
    return Counters(
        soma_init_entries=0,
        total_repos=0,
        repos_with_refs=0,
        checked=0,
        stale=0,
        up_to_date=0,
        skipped=0,
        warnings=0,
        errors=0,
    )

