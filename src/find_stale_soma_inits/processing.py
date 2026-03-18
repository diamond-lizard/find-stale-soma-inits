#!/usr/bin/env python3
"""Main processing loop for repo staleness checking.

Processes the elpaca bootstrap repo and all soma init files,
then writes output and prints the summary.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from requests_cache import CachedSession

from find_stale_soma_inits.error_tracker import ErrorThresholdTracker
from find_stale_soma_inits.exceptions import AbortRun
from find_stale_soma_inits.output_assembly import assemble_output
from find_stale_soma_inits.process_inits import (
    process_elpaca,
    process_soma_inits,
)
from find_stale_soma_inits.progress import make_counters
from find_stale_soma_inits.signal_handler import handle_interrupt
from find_stale_soma_inits.summary import print_summary
from find_stale_soma_inits.types import ErrorEntry, RepoInfo, StaleResult
from find_stale_soma_inits.writer import write_output


def run_processing_loop(
    session: CachedSession,
    urls_accessed: set[str],
    elpaca_repo: RepoInfo,
    soma_inits: list[str],
    emacs_dir: str,
    output_file: str,
    quiet: bool,
) -> None:
    """Run the full processing loop and write output.

    Processes elpaca bootstrap, then each soma init file.
    Handles AbortRun and KeyboardInterrupt for partial results.

    Input: session - configured API session;
           urls_accessed - URL tracking set for cache cleanup;
           elpaca_repo - extracted elpaca bootstrap repo;
           soma_inits - list of soma-init symbols;
           emacs_dir - Emacs config directory;
           output_file - path or '-'; quiet - suppress output.
    Output: None. Writes JSON and prints summary.
    """
    counters = make_counters()
    counters["soma_init_entries"] = len(soma_inits)
    results: list[StaleResult] = []
    errors: list[ErrorEntry] = []
    tracker = ErrorThresholdTracker()
    try:
        process_elpaca(
            elpaca_repo, session, counters, results, errors,
            quiet=quiet, tracker=tracker,
        )
        process_soma_inits(
            soma_inits, emacs_dir, session, counters,
            results, errors, quiet=quiet, tracker=tracker,
        )
    except (KeyboardInterrupt, AbortRun) as exc:
        reason = exc.reason if isinstance(exc, AbortRun) else "Interrupted"
        handle_interrupt(
            output_file, results, errors, counters,
            quiet=quiet, reason=reason,
        )
    output = assemble_output(results, errors)
    write_output(output_file, output)
    print_summary(counters, quiet=quiet)
    _cleanup_cache(session, urls_accessed)


def _cleanup_cache(
    session: CachedSession, urls_accessed: set[str],
) -> None:
    """Clean up stale cache entries after a successful run.

    Input: session - the CachedSession; urls_accessed - URLs used.
    Output: None. Removes stale entries from the cache.
    """
    try:
        from find_stale_soma_inits.cache import cleanup_cache
        cleanup_cache(session, urls_accessed)
    except ImportError:
        pass
