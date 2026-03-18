#!/usr/bin/env python3
"""Tests for HTTP error classification, network errors, and field validation."""
from __future__ import annotations

import requests

from find_stale_soma_inits.errors import (
    ErrorClassification,
    classify_http_error,
    handle_network_error,
    make_api_error,
    require_field,
)
from find_stale_soma_inits.exceptions import APIError


def test_classify_404_returns_not_found() -> None:
    """404 is classified as NOT_FOUND."""
    assert classify_http_error(404) == ErrorClassification.NOT_FOUND


def test_classify_400_returns_non_retryable() -> None:
    """400 is classified as NON_RETRYABLE_4XX."""
    result = classify_http_error(400)
    assert result == ErrorClassification.NON_RETRYABLE_4XX


def test_classify_422_returns_non_retryable() -> None:
    """422 is classified as NON_RETRYABLE_4XX."""
    result = classify_http_error(422)
    assert result == ErrorClassification.NON_RETRYABLE_4XX


def test_classify_500_returns_retryable() -> None:
    """500 is classified as RETRYABLE_5XX."""
    assert classify_http_error(500) == ErrorClassification.RETRYABLE_5XX


def test_classify_502_returns_retryable() -> None:
    """502 is classified as RETRYABLE_5XX."""
    assert classify_http_error(502) == ErrorClassification.RETRYABLE_5XX


def test_classify_does_not_raise() -> None:
    """Classification returns strings, never raises exceptions."""
    for code in [400, 401, 403, 404, 422, 500, 502, 503]:
        result = classify_http_error(code)
        assert isinstance(result, str)


def test_make_api_error_404_includes_auth_note() -> None:
    """404 error message includes auth/deleted repo note."""
    err = make_api_error(ErrorClassification.NOT_FOUND, 404, "api.github.com")
    assert "not found" in err.message
    assert "token permissions" in err.message
    assert err.host == "api.github.com"


def test_make_api_error_4xx_non_retryable() -> None:
    """Non-retryable 4xx error includes status code."""
    err = make_api_error(ErrorClassification.NON_RETRYABLE_4XX, 422, "h")
    assert "422" in err.message
    assert "non-retryable" in err.message


def test_make_api_error_5xx() -> None:
    """5xx error includes status code."""
    err = make_api_error(ErrorClassification.RETRYABLE_5XX, 500, "h")
    assert "500" in err.message


def test_handle_network_error_extracts_host() -> None:
    """Network error handler extracts host from URL."""
    exc = ConnectionError("refused")
    err = handle_network_error(exc, "https://api.github.com/repos/a/b")
    assert err.host == "api.github.com"
    assert "ConnectionError" in err.message


def test_handle_network_error_unknown_host() -> None:
    """Network error handler uses 'unknown' for unparseable URLs."""
    exc = TimeoutError("timed out")
    err = handle_network_error(exc, "not-a-url")
    assert err.host == "unknown"


def test_require_field_present() -> None:
    """require_field returns the value when present."""
    data: dict[str, object] = {"default_branch": "main"}
    assert require_field(data, "default_branch", "h") == "main"


def test_require_field_missing_raises() -> None:
    """require_field raises APIError when field is missing."""
    import pytest
    data: dict[str, object] = {"other": "val"}
    with pytest.raises(APIError, match="default_branch"):
        require_field(data, "default_branch", "api.github.com")
