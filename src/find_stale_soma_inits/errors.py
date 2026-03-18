#!/usr/bin/env python3
"""HTTP error classification and per-host error threshold tracking."""
from __future__ import annotations

from find_stale_soma_inits.exceptions import APIError


class ErrorClassification:
    """Constants for HTTP error classification results."""

    RETRYABLE_5XX = "retryable_5xx"
    NON_RETRYABLE_4XX = "non_retryable_4xx"
    NOT_FOUND = "not_found"


def classify_http_error(
    status_code: int,
) -> str:
    """Classify an HTTP error status code.

    Rate-limited responses (429, 403 rate limit) never reach this
    function; they are handled upstream by the response pipeline.

    Input: status_code - the HTTP status code.
    Output: an ErrorClassification constant string.
    """
    if status_code == 404:
        return ErrorClassification.NOT_FOUND
    if 400 <= status_code < 500:
        return ErrorClassification.NON_RETRYABLE_4XX
    return ErrorClassification.RETRYABLE_5XX


def make_api_error(
    classification: str,
    status_code: int,
    host: str,
) -> APIError:
    """Convert an error classification into an APIError exception.

    Input: classification - from classify_http_error;
           status_code - original HTTP status code;
           host - the API host that returned the error.
    Output: an APIError with a descriptive message.
    """
    if classification == ErrorClassification.NOT_FOUND:
        return APIError(
            f"HTTP 404: repository not found (possible deleted"
            f" repo or insufficient token permissions)",
            host=host,
        )
    if classification == ErrorClassification.NON_RETRYABLE_4XX:
        return APIError(
            f"HTTP {status_code}: non-retryable client error",
            host=host,
        )
    return APIError(
        f"HTTP {status_code}: server error",
        host=host,
    )


def handle_network_error(exc: Exception, url: str) -> APIError:
    """Convert a network-level exception into an APIError.

    Handles timeout, connection, DNS resolution, and SSL errors.
    Extracts the target host from the request URL for error tracking.

    Input: exc - the requests exception; url - the request URL.
    Output: an APIError with a descriptive message and host.
    """
    from urllib.parse import urlparse

    host = urlparse(url).hostname or "unknown"
    name = type(exc).__name__
    return APIError(f"Network error ({name}): {exc}", host=host)


def require_field(
    data: dict[str, object],
    field: str,
    host: str,
) -> object:
    """Extract a required field from an API response dict.

    Input: data - parsed JSON response; field - expected key;
           host - API host for error reporting.
    Output: the field value.
    Raises APIError if the field is missing.
    """
    if field not in data:
        raise APIError(
            f"Missing expected field '{field}' in API response",
            host=host,
        )
    return data[field]
