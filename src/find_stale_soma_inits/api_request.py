#!/usr/bin/env python3
"""Internal request helper with rate-limit and 5xx retry logic."""
from __future__ import annotations

import time
from functools import partial
from typing import TYPE_CHECKING
from urllib.parse import urlparse

if TYPE_CHECKING:
    from requests_cache import CachedSession

    from find_stale_soma_inits.error_tracker import ErrorThresholdTracker

import requests as req_lib
from tenacity import retry, retry_if_exception_type

from find_stale_soma_inits.errors import (
    ErrorClassification,
    classify_http_error,
    handle_network_error,
    make_api_error,
)
from find_stale_soma_inits.exceptions import RateLimited
from find_stale_soma_inits.response import process_response
from find_stale_soma_inits.retry import (
    inter_request_delay,
    notify_rate_limit,
    rate_limit_stop,
    rate_limit_wait,
)

_TIMEOUT = 30
_5XX_DELAY = 5


def _make_request(
    session: CachedSession,
    url: str,
    quiet: bool,
) -> tuple[dict[str, object], int]:
    """Make a single API request with rate-limit retry via tenacity.

    Input: session - CachedSession; url - API URL; quiet flag.
    Output: (parsed_json, status_code) tuple.
    """
    @retry(
        retry=retry_if_exception_type(RateLimited),
        wait=rate_limit_wait,
        stop=rate_limit_stop,
        before_sleep=partial(notify_rate_limit, quiet=quiet),
        reraise=True,
    )
    def _do() -> tuple[dict[str, object], int]:
        inter_request_delay()
        response = session.get(url, timeout=_TIMEOUT)
        return process_response(response)

    return _do()


def request_with_5xx_retry(
    session: CachedSession,
    url: str,
    quiet: bool,
    tracker: ErrorThresholdTracker,
) -> dict[str, object]:
    """Make request, retrying retryable 5xx errors once after 5s.

    Input: session - CachedSession; url - API URL;
           quiet - suppress notifications; tracker - error tracker.
    Output: parsed JSON dict for successful requests.
    Raises APIError for non-retryable errors or failed retries.
    """
    host = urlparse(url).hostname or "unknown"
    try:
        parsed, status = _make_request(session, url, quiet)
    except req_lib.exceptions.RequestException as exc:
        raise handle_network_error(exc, url) from exc
    if status < 400:
        return parsed
    classification = classify_http_error(status)
    if classification != ErrorClassification.RETRYABLE_5XX:
        tracker.record_error(host)
        tracker.check_threshold(host)
        raise make_api_error(classification, status, host)
    tracker.record_error(host)
    time.sleep(_5XX_DELAY)
    try:
        parsed, status = _make_request(session, url, quiet)
    except req_lib.exceptions.RequestException as exc:
        tracker.record_error(host)
        tracker.check_threshold(host)
        raise handle_network_error(exc, url) from exc
    if status >= 400:
        tracker.record_error(host)
        tracker.check_threshold(host)
        raise make_api_error(classify_http_error(status), status, host)
    tracker.forgive_error(host)
    return parsed
