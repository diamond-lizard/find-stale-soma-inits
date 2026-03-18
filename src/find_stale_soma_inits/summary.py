#!/usr/bin/env python3
"""Multi-line summary output for the processing run.

Prints a formatted summary of processing counters to stderr.
Suppressed when quiet mode is active.
"""
from __future__ import annotations

import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from find_stale_soma_inits.progress import Counters


def print_summary(counters: Counters, *, quiet: bool) -> None:
    """Print the multi-line processing summary to stderr.

    Displays all accumulated counters in a formatted block.
    Suppressed entirely when quiet is True.

    Input: counters - accumulated processing counters;
           quiet - suppress output if True.
    Output: None. Prints to stderr unless quiet.
    """
    if quiet:
        return
    lines = _format_summary(counters)
    for line in lines:
        print(line, file=sys.stderr)


def _format_summary(counters: Counters) -> list[str]:
    """Format the summary as a list of display lines.

    Input: counters - accumulated processing counters.
    Output: list of formatted strings, one per summary line.
    """
    return [
        "",
        f"Entries in soma-inits: {counters['soma_init_entries']}",
        f"Total repos:           {counters['total_repos']}",
        f"Repos with refs:       {counters['repos_with_refs']}",
        f"Repos checked:         {counters['checked']}",
        f"  Stale:               {counters['stale']}",
        f"  Up to date:          {counters['up_to_date']}",
        f"Skipped:               {counters['skipped']}",
        f"Warnings:              {counters['warnings']}",
        f"Errors:                {counters['errors']}",
    ]
