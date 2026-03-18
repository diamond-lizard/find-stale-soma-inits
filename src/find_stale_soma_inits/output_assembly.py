#!/usr/bin/env python3
"""Sorting and assembly of the final JSON output structure.

Sorts stale result entries and error entries, then assembles
the top-level OutputData dict for JSON serialization.
"""
from __future__ import annotations

from find_stale_soma_inits.types import ErrorEntry, OutputData, StaleResult


def _error_sort_key(entry: ErrorEntry) -> tuple[str, int, str]:
    """Compute sort key for an error entry.

    Sorts by init_file, then file-level errors (no repo identifier)
    before repo-level errors, then by repo identifier.

    Input: entry - an ErrorEntry dict.
    Output: tuple of (init_file, has_repo_flag, repo_identifier).
    """
    repo_id = entry.get("repo_url", entry.get("repo", ""))
    has_repo = 0 if not repo_id else 1
    return (entry["init_file"], has_repo, repo_id)


def _result_sort_key(entry: StaleResult) -> tuple[str, str]:
    """Compute sort key for a stale result entry.

    Sorts by init_file, then by OWNER/REPO extracted from repo_url.

    Input: entry - a StaleResult dict.
    Output: tuple of (init_file, owner_repo).
    """
    path = entry["repo_url"].removeprefix("https://github.com/")
    return (entry["init_file"], path)


def assemble_output(
    results: list[StaleResult],
    errors: list[ErrorEntry],
    *,
    interrupted: bool = False,
) -> OutputData:
    """Assemble the final JSON output structure.

    Sorts results and errors, then constructs the OutputData dict.
    The 'interrupted' field is included only when True.

    Input: results - list of stale result entries;
           errors - list of error entries;
           interrupted - whether the run was interrupted.
    Output: OutputData with sorted results and errors.
    """
    sorted_results = sorted(results, key=_result_sort_key)
    sorted_errors = sorted(errors, key=_error_sort_key)
    output: OutputData = OutputData(
        results=sorted_results,
        errors=sorted_errors,
    )
    if interrupted:
        output["interrupted"] = True
    return output
