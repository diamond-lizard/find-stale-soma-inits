#!/usr/bin/env python3
"""Response processing pipeline for GitHub API responses."""
from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from requests import Response

from find_stale_soma_inits.exceptions import APIError, RateLimited
from find_stale_soma_inits.response_checks import (
    check_content_length,
    check_content_type,
    extract_host,
    read_body,
)


def _parse_json(body: bytes, host: str) -> dict[str, object]:
    """Parse bytes as JSON, expecting a JSON object (dict).

    Input: body - raw response bytes; host - for error reporting.
    Output: parsed JSON dict.
    Raises APIError on malformed JSON or non-object JSON.
    """
    try:
        result = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise APIError(
            f"Malformed JSON response: {exc}", host=host
        ) from exc
    if not isinstance(result, dict):
        raise APIError("Expected JSON object, got other type", host=host)
    return result


def _is_403_rate_limited(
    response: Response, body: dict[str, object]
) -> bool:
    """Check if a 403 response indicates a rate limit.

    Input: response - the 403 Response; body - parsed JSON body.
    Output: True if rate-limited, False otherwise.
    """
    if response.headers.get("x-ratelimit-remaining") == "0":
        return True
    message = body.get("message", "")
    return (
        isinstance(message, str)
        and "secondary rate limit" in message.lower()
    )


def process_response(
    response: Response,
) -> tuple[dict[str, object], int]:
    """Process an API response through the validation pipeline.

    Pipeline order: 429 check, Content-Length, Content-Type,
    streaming body read, JSON parse, 403 rate limit check.

    Input: response - the raw requests.Response from the API call.
    Output: (parsed_json, status_code) tuple.
    Raises RateLimited for rate-limited responses (429 or 403).
    Raises APIError for invalid, oversized, or malformed responses.
    """
    if response.status_code == 429:
        raise RateLimited(response=response)
    host = extract_host(response)
    check_content_length(response)
    check_content_type(response)
    body_bytes = read_body(response)
    parsed = _parse_json(body_bytes, host)
    if response.status_code == 403 and _is_403_rate_limited(
        response, parsed
    ):
        raise RateLimited(response=response)
    return parsed, response.status_code
