#!/usr/bin/env python3
"""Init file processing: elpaca bootstrap and soma init files.

Iterates over init files, extracts repos, and delegates per-repo
processing. Catches FileProcessingError for file-level failures.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from requests_cache import CachedSession

    from find_stale_soma_inits.error_tracker import ErrorThresholdTracker
    from find_stale_soma_inits.progress import Counters
    from find_stale_soma_inits.types import ErrorEntry, RepoInfo, StaleResult

from find_stale_soma_inits.exceptions import FileProcessingError
from find_stale_soma_inits.output import make_file_error_entry
from find_stale_soma_inits.process_repo import process_one_repo
from find_stale_soma_inits.soma_extract import extract_repos
from find_stale_soma_inits.soma_parser import read_soma_init, resolve_init_path


def process_elpaca(
    elpaca_repo: RepoInfo,
    session: CachedSession,
    counters: Counters,
    results: list[StaleResult],
    errors: list[ErrorEntry],
    *,
    quiet: bool,
    tracker: ErrorThresholdTracker,
) -> None:
    """Process the elpaca bootstrap repo.

    Input: elpaca_repo - extracted elpaca repo metadata;
           session - API session; counters - running counters;
           results - stale entries; errors - error entries;
           quiet - suppress output; tracker - error tracker.
    Output: None. Mutates counters, results, errors.
    """
    process_one_repo(
        elpaca_repo, session, counters, results, errors,
        quiet=quiet, tracker=tracker,
    )


def process_soma_inits(
    soma_inits: list[str],
    emacs_dir: str,
    session: CachedSession,
    counters: Counters,
    results: list[StaleResult],
    errors: list[ErrorEntry],
    *,
    quiet: bool,
    tracker: ErrorThresholdTracker,
) -> None:
    """Process all soma init files.

    For each symbol, resolves the file, parses it, and processes
    each extracted repo. File-level errors are caught and recorded.

    Input: soma_inits - list of soma-init symbols;
           emacs_dir - Emacs config directory;
           session - API session; counters - running counters;
           results - stale entries; errors - error entries;
           quiet - suppress output; tracker - error tracker.
    Output: None. Mutates counters, results, errors.
    """
    for symbol in soma_inits:
        init_file = f"{symbol}.el"
        try:
            path = resolve_init_path(symbol, emacs_dir)
            tree = read_soma_init(path, init_file)
            repos = extract_repos(tree, init_file)
        except FileProcessingError as exc:
            counters["errors"] += 1
            errors.append(make_file_error_entry(
                exc.init_file, exc.message,
            ))
            continue
        for repo in repos:
            process_one_repo(
                repo, session, counters, results, errors,
                quiet=quiet, tracker=tracker,
            )
