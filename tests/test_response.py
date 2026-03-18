#!/usr/bin/env python3
"""Tests for the response processing pipeline."""
from __future__ import annotations

import json

import pytest
from requests import Response

from find_stale_soma_inits.exceptions import APIError, RateLimited
from find_stale_soma_inits.response import process_response


def _make_response(
    status: int,
    body: bytes = b"{}",
    content_type: str = "application/json",
    headers: dict[str, str] | None = None,
) -> Response:
    """Build a Response with given status, body, and headers."""
    resp = Response()
    resp.status_code = status
    resp._content = body
    resp._content_consumed = True
    resp.url = "https://api.github.com/test"
    resp.headers["Content-Type"] = content_type
    if headers:
        resp.headers.update(headers)
    return resp


def test_429_raises_rate_limited() -> None:
    """429 response raises RateLimited immediately."""
    resp = _make_response(429)
    with pytest.raises(RateLimited):
        process_response(resp)


def test_403_primary_rate_limit() -> None:
    """403 with x-ratelimit-remaining: 0 raises RateLimited."""
    body = json.dumps({"message": "API rate limit exceeded"}).encode()
    resp = _make_response(403, body=body, headers={"x-ratelimit-remaining": "0"})
    with pytest.raises(RateLimited):
        process_response(resp)


def test_403_secondary_rate_limit() -> None:
    """403 with secondary rate limit message raises RateLimited."""
    body = json.dumps({"message": "You have hit a secondary rate limit"}).encode()
    resp = _make_response(403, body=body)
    with pytest.raises(RateLimited):
        process_response(resp)


def test_403_non_rate_limit_returns_tuple() -> None:
    """403 without rate limit indicators returns (parsed_json, 403)."""
    body = json.dumps({"message": "Forbidden"}).encode()
    resp = _make_response(403, body=body, headers={"x-ratelimit-remaining": "10"})
    parsed, status = process_response(resp)
    assert status == 403
    assert parsed["message"] == "Forbidden"


def test_content_length_too_large() -> None:
    """Response with Content-Length > 10 MB raises APIError."""
    resp = _make_response(200, headers={"Content-Length": "20000000"})
    with pytest.raises(APIError, match="too large"):
        process_response(resp)


def test_non_json_content_type() -> None:
    """Response with non-JSON Content-Type raises APIError."""
    resp = _make_response(200, content_type="text/html")
    with pytest.raises(APIError, match="Content-Type"):
        process_response(resp)


def test_valid_200_json() -> None:
    """Valid 200 JSON response returns (parsed_json, 200)."""
    body = json.dumps({"default_branch": "main"}).encode()
    resp = _make_response(200, body=body)
    parsed, status = process_response(resp)
    assert status == 200
    assert parsed["default_branch"] == "main"


def test_malformed_json() -> None:
    """Malformed JSON body raises APIError."""
    resp = _make_response(200, body=b"not json{{{")
    with pytest.raises(APIError, match="Malformed JSON"):
        process_response(resp)


def test_non_rate_limited_error_returns_tuple() -> None:
    """Non-rate-limited error with valid JSON returns (parsed_json, status)."""
    body = json.dumps({"message": "Not Found"}).encode()
    resp = _make_response(404, body=body)
    parsed, status = process_response(resp)
    assert status == 404
    assert parsed["message"] == "Not Found"
