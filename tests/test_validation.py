#!/usr/bin/env python3
"""Tests for OWNER/REPO validation."""
from __future__ import annotations

import pytest

from find_stale_soma_inits.exceptions import ValidationError
from find_stale_soma_inits.validation import validate_owner_repo


def test_valid_alphanumeric() -> None:
    """Valid alphanumeric OWNER/REPO passes."""
    validate_owner_repo("owner/repo", "test.el")


def test_valid_hyphens() -> None:
    """OWNER/REPO with hyphens passes."""
    validate_owner_repo("my-owner/my-repo", "test.el")


def test_valid_dots() -> None:
    """OWNER/REPO with dots passes."""
    validate_owner_repo("my.owner/my.repo", "test.el")


def test_valid_underscores() -> None:
    """OWNER/REPO with underscores passes."""
    validate_owner_repo("my_owner/my_repo", "test.el")


def test_valid_mixed_chars() -> None:
    """OWNER/REPO with mixed valid characters passes."""
    validate_owner_repo("Owner-1.2_3/Repo-4.5_6", "test.el")


def test_invalid_path_separator() -> None:
    """OWNER/REPO with extra path separators raises ValidationError."""
    with pytest.raises(ValidationError) as exc_info:
        validate_owner_repo("owner/repo/extra", "test.el")
    assert exc_info.value.repo == "owner/repo/extra"


def test_invalid_whitespace() -> None:
    """OWNER/REPO with whitespace raises ValidationError."""
    with pytest.raises(ValidationError) as exc_info:
        validate_owner_repo("own er/repo", "test.el")
    assert exc_info.value.repo == "own er/repo"


def test_invalid_control_characters() -> None:
    """OWNER/REPO with control characters raises ValidationError."""
    with pytest.raises(ValidationError):
        validate_owner_repo("owner\x00/repo", "test.el")


def test_invalid_empty_owner() -> None:
    """Empty owner component raises ValidationError."""
    with pytest.raises(ValidationError) as exc_info:
        validate_owner_repo("/repo", "test.el")
    assert "empty" in exc_info.value.message.lower()


def test_invalid_empty_repo() -> None:
    """Empty repo component raises ValidationError."""
    with pytest.raises(ValidationError) as exc_info:
        validate_owner_repo("owner/", "test.el")
    assert "empty" in exc_info.value.message.lower()


def test_invalid_missing_slash() -> None:
    """String without slash raises ValidationError."""
    with pytest.raises(ValidationError):
        validate_owner_repo("noslash", "test.el")


def test_error_contains_raw_string() -> None:
    """ValidationError contains the raw invalid string."""
    with pytest.raises(ValidationError) as exc_info:
        validate_owner_repo("bad value", "init.el")
    assert exc_info.value.repo == "bad value"


def test_error_contains_init_file() -> None:
    """ValidationError contains the init file name."""
    with pytest.raises(ValidationError) as exc_info:
        validate_owner_repo("bad value", "soma-test-init.el")
    assert exc_info.value.init_file == "soma-test-init.el"


def test_error_contains_message() -> None:
    """ValidationError contains a descriptive message."""
    with pytest.raises(ValidationError) as exc_info:
        validate_owner_repo("bad value", "test.el")
    assert len(exc_info.value.message) > 0
