#!/usr/bin/env python3
"""TypedDicts for all structured data used across the project."""
from __future__ import annotations

from typing import TypedDict


class StaleResult(TypedDict):
    """A repo entry where the pinned commit is behind the default branch.

    Fields:
        init_file: The soma init file name or 'init.el' for elpaca bootstrap.
        repo_url: Canonical GitHub URL 'https://github.com/OWNER/REPO'.
        pinned_ref: The :ref value from the init file.
    """

    init_file: str
    repo_url: str
    pinned_ref: str


class _ErrorEntryRequired(TypedDict):
    """Required fields for error entries."""

    init_file: str
    error: str


class ErrorEntry(_ErrorEntryRequired, total=False):
    """An error encountered during processing.

    Fields:
        init_file: Always present. The soma init file name or 'init.el'.
        error: Always present. Descriptive error message.
        repo_url: Present for API/network errors.
        repo: Present for validation errors (raw invalid string).
    """

    repo_url: str
    repo: str


class _RepoInfoRequired(TypedDict):
    """Required fields for repo info."""

    owner: str
    repo: str
    init_file: str


class RepoInfo(_RepoInfoRequired, total=False):
    """Metadata extracted from an init file for a single repo.

    Fields:
        owner: Always present. Repository owner from OWNER/REPO.
        repo: Always present. Repository name from OWNER/REPO.
        host: Optional. Hosting service (e.g., 'github', 'gitlab.com').
        init_file: Always present. The soma init file name or 'init.el'.
        ref: Optional. The pinned :ref SHA, absent if not specified.
    """

    host: str
    ref: str


class _OutputDataRequired(TypedDict):
    """Required fields for output data."""

    results: list[StaleResult]
    errors: list[ErrorEntry]


class OutputData(_OutputDataRequired, total=False):
    """Top-level JSON output structure.

    Fields:
        results: List of stale repo entries.
        errors: List of error entries.
        interrupted: True if the run was interrupted.
    """

    interrupted: bool


class CompareResult(TypedDict):
    """Result of comparing a pinned SHA against the default branch.

    Fields:
        status: Translated status name (see TASK-09800).
        ahead_by: Commits the head is ahead of the base.
        behind_by: Commits the head is behind the base.
        merge_base_sha: SHA of the merge-base commit.
    """

    status: str
    ahead_by: int
    behind_by: int
    merge_base_sha: str
