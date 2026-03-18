#!/usr/bin/env python3
"""Construction and assembly of JSON output structures.

Builds stale result entries, error entries, and assembles the
final sorted output object for JSON serialization.
"""
from __future__ import annotations

from find_stale_soma_inits.types import ErrorEntry, OutputData, StaleResult


def make_stale_result(
    init_file: str,
    owner: str,
    repo: str,
    pinned_ref: str,
) -> StaleResult:
    """Construct a stale result entry.

    Input: init_file - soma init file name or 'init.el';
           owner - repo owner; repo - repo name;
           pinned_ref - the :ref value from the init file.
    Output: StaleResult with init_file, repo_url, pinned_ref.
    """
    repo_url = f"https://github.com/{owner}/{repo}"
    return StaleResult(
        init_file=init_file,
        repo_url=repo_url,
        pinned_ref=pinned_ref,
    )


def make_api_error_entry(
    init_file: str,
    owner: str,
    repo: str,
    error: str,
) -> ErrorEntry:
    """Construct an error entry for API/network errors.

    Input: init_file - soma init file name or 'init.el';
           owner - repo owner; repo - repo name;
           error - descriptive error message.
    Output: ErrorEntry with init_file, error, and repo_url.
    """
    repo_url = f"https://github.com/{owner}/{repo}"
    return ErrorEntry(init_file=init_file, error=error, repo_url=repo_url)


def make_validation_error_entry(
    init_file: str,
    raw_repo: str,
    error: str,
) -> ErrorEntry:
    """Construct an error entry for validation errors.

    Input: init_file - soma init file name or 'init.el';
           raw_repo - the raw invalid OWNER/REPO string;
           error - descriptive error message.
    Output: ErrorEntry with init_file, error, and repo field.
    """
    return ErrorEntry(init_file=init_file, error=error, repo=raw_repo)


def make_file_error_entry(
    init_file: str,
    error: str,
) -> ErrorEntry:
    """Construct an error entry for file-level errors.

    File-level errors include missing, oversized, or unparseable
    init files. They have only init_file and error fields.

    Input: init_file - soma init file name or 'init.el';
           error - descriptive error message.
    Output: ErrorEntry with init_file and error only.
    """
    return ErrorEntry(init_file=init_file, error=error)
