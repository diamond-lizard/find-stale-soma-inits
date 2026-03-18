#!/usr/bin/env python3
"""Progress message output for repo processing.

Emits per-repo progress messages to stderr during processing.
All output is suppressed when quiet mode is active.
"""
from __future__ import annotations

import sys


def emit_checking(
    owner_repo: str, init_file: str, *, quiet: bool,
) -> None:
    """Emit a progress message for a repo being API-checked.

    Input: owner_repo - 'OWNER/REPO' string;
           init_file - the init file name;
           quiet - suppress output if True.
    Output: None. Prints to stderr unless quiet.
    """
    if not quiet:
        print(
            f"Checking {owner_repo} for {init_file}...",
            file=sys.stderr,
        )


def emit_skipping(
    owner_repo: str,
    init_file: str,
    reason: str,
    *,
    quiet: bool,
) -> None:
    """Emit a progress message for a skipped repo.

    Input: owner_repo - 'OWNER/REPO' string;
           init_file - the init file name;
           reason - why the repo is skipped;
           quiet - suppress output if True.
    Output: None. Prints to stderr unless quiet.
    """
    if not quiet:
        print(
            f"Skipping {owner_repo} for {init_file} ({reason})...",
            file=sys.stderr,
        )


def emit_validation_error(
    raw_repo: str,
    init_file: str,
    reason: str,
    *,
    quiet: bool,
) -> None:
    """Emit a progress message for a validation failure.

    Input: raw_repo - the raw invalid string;
           init_file - the init file name;
           reason - the validation error message;
           quiet - suppress output if True.
    Output: None. Prints to stderr unless quiet.
    """
    if not quiet:
        print(
            f"Invalid repo '{raw_repo}' in {init_file}: {reason}",
            file=sys.stderr,
        )
