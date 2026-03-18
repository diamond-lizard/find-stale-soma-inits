#!/usr/bin/env python3
"""Rate limit detection and retry logic for GitHub API requests."""
from __future__ import annotations

import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from requests import Response


def is_rate_limited(
    status_code: int,
    headers: dict[str, str],
    body: dict[str, object],
) -> bool:
    """Classify whether a response indicates a rate limit.

    Classification rules:
    (1) Status 429 is always a rate limit.
    (2) Status 403 with x-ratelimit-remaining header of '0' is primary.
    (3) Status 403 with 'secondary rate limit' in JSON message is secondary.
    (4) Otherwise, not a rate limit.

    Input: status_code - HTTP status code; headers - response headers;
           body - parsed JSON response body.
    Output: True if rate-limited, False otherwise.
    """
    if status_code == 429:
        return True
    if status_code != 403:
        return False
    if headers.get("x-ratelimit-remaining") == "0":
        return True
    message = body.get("message", "")
    return (
        isinstance(message, str)
        and "secondary rate limit" in message.lower()
    )


def _parse_int_header(value: str | None) -> int | None:
    """Parse a header value as an integer, returning None on failure.

    Input: value - header string or None.
    Output: parsed integer, or None if absent or unparseable.
    """
    if value is None:
        return None
    try:
        return int(value)
    except (ValueError, OverflowError):
        return None


def compute_wait_time(response: Response) -> int:
    """Compute how long to wait before retrying a rate-limited request.

    Priority: (a) x-ratelimit-reset minus current time when
    x-ratelimit-remaining is '0'; (b) retry-after header;
    (c) default 60 seconds. A floor of max(1, wait) is applied.

    Input: response - the rate-limited requests.Response.
    Output: wait time in seconds (at least 1).
    """
    headers = response.headers
    if headers.get("x-ratelimit-remaining") == "0":
        reset_val = _parse_int_header(headers.get("x-ratelimit-reset"))
        if reset_val is not None:
            return max(1, reset_val - int(time.time()))
    retry_val = _parse_int_header(headers.get("retry-after"))
    if retry_val is not None:
        return max(1, retry_val)
    return 60
