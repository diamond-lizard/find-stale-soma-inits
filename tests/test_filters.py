#!/usr/bin/env python3
"""Tests for repo metadata filtering (host check, ref check)."""
from __future__ import annotations

import pytest

from find_stale_soma_inits.exceptions import SkipRepo
from find_stale_soma_inits.filters import check_has_ref, check_host_is_github
from find_stale_soma_inits.types import RepoInfo


def _make_repo(**kwargs: str) -> RepoInfo:
    """Build a RepoInfo with defaults for required fields."""
    base: dict[str, str] = {"owner": "o", "repo": "r", "init_file": "t.el"}
    base.update(kwargs)
    return RepoInfo(**base)  # type: ignore[typeddict-item]


def test_github_host_passes() -> None:
    """GitHub host does not raise."""
    check_host_is_github(_make_repo(host="github"))


def test_github_host_uppercase_passes() -> None:
    """Host check is case-insensitive: GITHUB passes."""
    check_host_is_github(_make_repo(host="GITHUB"))


def test_github_host_mixed_case_passes() -> None:
    """Host check is case-insensitive: GitHub passes."""
    check_host_is_github(_make_repo(host="GitHub"))


def test_non_github_host_raises() -> None:
    """Non-GitHub host raises SkipRepo with is_warning=False."""
    with pytest.raises(SkipRepo) as exc_info:
        check_host_is_github(_make_repo(host="gitlab"))
    assert exc_info.value.is_warning is False


def test_missing_host_raises() -> None:
    """Missing host raises SkipRepo with is_warning=True."""
    with pytest.raises(SkipRepo) as exc_info:
        check_host_is_github(_make_repo())
    assert exc_info.value.is_warning is True


def test_present_ref_passes() -> None:
    """Present ref does not raise."""
    check_has_ref(_make_repo(ref="abc123"))


def test_missing_ref_raises() -> None:
    """Missing ref raises SkipRepo with is_warning=True."""
    with pytest.raises(SkipRepo) as exc_info:
        check_has_ref(_make_repo())
    assert exc_info.value.is_warning is True
