#!/usr/bin/env python3
"""Tests for rate limit detection, wait time, and retry logic."""
from __future__ import annotations


import time

from requests import Response

from find_stale_soma_inits.rate_limit import compute_wait_time, is_rate_limited


def _make_response(
    status: int = 200,
    headers: dict[str, str] | None = None,
) -> Response:
    """Build a minimal Response with given status and headers."""
    resp = Response()
    resp.status_code = status
    if headers:
        resp.headers.update(headers)
    return resp


def test_403_primary_rate_limit_classified() -> None:
    """403 with x-ratelimit-remaining: 0 is classified as rate-limited."""
    headers = {"x-ratelimit-remaining": "0"}
    assert is_rate_limited(403, headers, {}) is True


def test_403_secondary_rate_limit_classified() -> None:
    """403 with secondary rate limit message is classified as rate-limited."""
    body: dict[str, object] = {"message": "You have hit a secondary rate limit"}
    assert is_rate_limited(403, {}, body) is True


def test_403_not_rate_limited() -> None:
    """403 without rate limit indicators is not rate-limited."""
    body: dict[str, object] = {"message": "Forbidden"}
    headers = {"x-ratelimit-remaining": "10"}
    assert is_rate_limited(403, headers, body) is False


def test_429_always_rate_limited() -> None:
    """429 is always classified as rate-limited."""
    assert is_rate_limited(429, {}, {}) is True


def test_200_not_rate_limited() -> None:
    """200 is never rate-limited."""
    assert is_rate_limited(200, {}, {}) is False


def test_wait_time_from_ratelimit_reset() -> None:
    """Wait time computed from x-ratelimit-reset header."""
    future = int(time.time()) + 30
    resp = _make_response(429, {"x-ratelimit-remaining": "0", "x-ratelimit-reset": str(future)})
    wait = compute_wait_time(resp)
    assert 28 <= wait <= 32


def test_wait_time_from_retry_after() -> None:
    """Wait time computed from retry-after header."""
    resp = _make_response(429, {"retry-after": "45"})
    assert compute_wait_time(resp) == 45


def test_wait_time_default_60() -> None:
    """Default 60s wait when no headers present."""
    resp = _make_response(429)
    assert compute_wait_time(resp) == 60


def test_wait_time_fallback_unparseable_reset() -> None:
    """Falls back to retry-after when x-ratelimit-reset is unparseable."""
    resp = _make_response(429, {
        "x-ratelimit-remaining": "0",
        "x-ratelimit-reset": "not-a-number",
        "retry-after": "20",
    })
    assert compute_wait_time(resp) == 20


def test_wait_time_floor_applied() -> None:
    """max(1, wait) floor prevents zero or negative waits."""
    past = int(time.time()) - 100
    resp = _make_response(429, {"x-ratelimit-remaining": "0", "x-ratelimit-reset": str(past)})
    assert compute_wait_time(resp) == 1
