#!/usr/bin/env python3
"""End-to-end integration tests for JSON output structure."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

import pytest
from conftest import (
    PASS_ENTRY_EXISTS,
    SKIP_MSG,
    run_and_load,
)


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_full_run_produces_valid_json(tmp_path: Path) -> None:
    """Full run writes valid JSON with results and errors keys."""
    data = run_and_load(tmp_path)
    assert "results" in data
    assert "errors" in data
    assert isinstance(data["results"], list)
    assert isinstance(data["errors"], list)


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_results_sorted_by_init_file(tmp_path: Path) -> None:
    """Results array is sorted by init_file."""
    data = run_and_load(tmp_path)
    init_files = [r["init_file"] for r in data["results"]]
    assert init_files == sorted(init_files)


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_stale_entries_have_required_fields(tmp_path: Path) -> None:
    """Each stale entry has init_file, repo_url, pinned_ref."""
    data = run_and_load(tmp_path)
    for entry in data["results"]:
        assert "init_file" in entry
        assert "repo_url" in entry
        assert "pinned_ref" in entry


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_no_interrupted_field_on_success(tmp_path: Path) -> None:
    """Successful run does not include 'interrupted' field."""
    data = run_and_load(tmp_path)
    assert "interrupted" not in data
