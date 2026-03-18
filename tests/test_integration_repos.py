#!/usr/bin/env python3
"""Integration tests for elpaca bootstrap and soma init repo checking."""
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

_ELPACA_REPO_URL = "https://github.com/emacs-packages/elpaca"
_ELPACA_REF = "5543a4f0019edefe9d7f6697d551276d1ed2b28c"
_RAINBOW_REPO_URL = "https://github.com/emacs-packages/rainbow-mode"
_RAINBOW_REF = "a8a8e2007148e3ab6d8bd332988d52e46fdc6657"


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_elpaca_bootstrap_checked(tmp_path: Path) -> None:
    """Elpaca bootstrap repo is extracted and checked for staleness."""
    data = run_and_load(tmp_path)
    elpaca_results = [
        r for r in data["results"]
        if r["init_file"] == "init.el"
    ]
    elpaca_errors = [
        e for e in data["errors"]
        if e["init_file"] == "init.el"
    ]
    has_elpaca = len(elpaca_results) > 0 or len(elpaca_errors) > 0
    assert has_elpaca, "elpaca bootstrap not found in results or errors"


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_elpaca_stale_entry_fields(tmp_path: Path) -> None:
    """If elpaca is stale, its entry has the expected URL and ref."""
    data = run_and_load(tmp_path)
    elpaca_results = [
        r for r in data["results"]
        if r["init_file"] == "init.el"
    ]
    if elpaca_results:
        entry = elpaca_results[0]
        assert entry["repo_url"] == _ELPACA_REPO_URL
        assert entry["pinned_ref"] == _ELPACA_REF


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_soma_init_repo_checked(tmp_path: Path) -> None:
    """Soma init repo is extracted and staleness check runs."""
    data = run_and_load(tmp_path)
    rainbow_results = [
        r for r in data["results"]
        if r["repo_url"] == _RAINBOW_REPO_URL
    ]
    rainbow_errors = [
        e for e in data["errors"]
        if e.get("repo_url") == _RAINBOW_REPO_URL
    ]
    has_rainbow = len(rainbow_results) > 0 or len(rainbow_errors) > 0
    assert has_rainbow, "rainbow-mode repo not found in results or errors"


@pytest.mark.skipif(not PASS_ENTRY_EXISTS, reason=SKIP_MSG)
def test_soma_init_stale_entry_fields(tmp_path: Path) -> None:
    """If rainbow-mode is stale, its entry has expected fields."""
    data = run_and_load(tmp_path)
    rainbow_results = [
        r for r in data["results"]
        if r["repo_url"] == _RAINBOW_REPO_URL
    ]
    if rainbow_results:
        entry = rainbow_results[0]
        assert entry["init_file"] == "soma-rainbow-mode-init.el"
        assert entry["pinned_ref"] == _RAINBOW_REF
