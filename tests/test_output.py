#!/usr/bin/env python3
"""Tests for output formatting and assembly."""
from __future__ import annotations

from find_stale_soma_inits.output import (
    make_api_error_entry,
    make_file_error_entry,
    make_stale_result,
    make_validation_error_entry,
)


def test_stale_result_has_expected_fields() -> None:
    """Stale result entry has init_file, repo_url, pinned_ref."""
    result = make_stale_result("soma-foo-init.el", "owner", "repo", "abc123")
    assert result["init_file"] == "soma-foo-init.el"
    assert result["repo_url"] == "https://github.com/owner/repo"
    assert result["pinned_ref"] == "abc123"


def test_api_error_entry_has_repo_url() -> None:
    """API error entry includes repo_url field."""
    entry = make_api_error_entry("soma-bar-init.el", "own", "rp", "timeout")
    assert entry["init_file"] == "soma-bar-init.el"
    assert entry["error"] == "timeout"
    assert entry["repo_url"] == "https://github.com/own/rp"


def test_validation_error_entry_has_repo() -> None:
    """Validation error entry includes repo (raw invalid string)."""
    entry = make_validation_error_entry("soma-x-init.el", "bad//repo", "inv")
    assert entry["init_file"] == "soma-x-init.el"
    assert entry["error"] == "inv"
    assert entry["repo"] == "bad//repo"


def test_file_error_entry_has_only_init_and_error() -> None:
    """File-level error entry has only init_file and error."""
    entry = make_file_error_entry("soma-z-init.el", "File not found")
    assert entry["init_file"] == "soma-z-init.el"
    assert entry["error"] == "File not found"
    assert "repo_url" not in entry
    assert "repo" not in entry

