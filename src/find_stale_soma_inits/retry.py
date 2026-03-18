#!/usr/bin/env python3
"""Tenacity retry logic for rate-limited GitHub API requests."""
from __future__ import annotations

import sys
import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tenacity import RetryCallState

from find_stale_soma_inits.exceptions import AbortRun, RateLimited
from find_stale_soma_inits.rate_limit import compute_wait_time

_MAX_RETRIES = 10
_INTER_REQUEST_DELAY = 0.1


def _get_wait_from_state(retry_state: RetryCallState) -> int:
    """Extract wait time from the latest RateLimited exception.

    Input: retry_state - tenacity retry state with outcome.
    Output: wait time in seconds from the response headers.
    """
    assert retry_state.outcome is not None
    exc = retry_state.outcome.exception()
    assert isinstance(exc, RateLimited)
    return compute_wait_time(exc.response)


def rate_limit_wait(retry_state: RetryCallState) -> int:
    """Tenacity custom wait callback for rate limit retries.

    On first retry, uses header-derived wait time. On subsequent
    retries, uses the greater of header wait and doubled previous wait.

    Input: retry_state - tenacity state with attempt number and outcome.
    Output: seconds to wait before the next retry.
    """
    header_wait = _get_wait_from_state(retry_state)
    attempt = retry_state.attempt_number
    if attempt <= 1:
        return header_wait
    prev_wait = getattr(retry_state, "_prev_wait", header_wait)
    doubled = prev_wait * 2
    wait = max(header_wait, doubled)
    retry_state._prev_wait = wait  # type: ignore[attr-defined]
    return wait


def rate_limit_stop(retry_state: RetryCallState) -> bool:
    """Tenacity stop callback: abort after 10 consecutive retries.

    Input: retry_state - tenacity state with attempt number.
    Output: True to stop retrying (raises AbortRun), False to continue.
    """
    if retry_state.attempt_number > _MAX_RETRIES:
        raise AbortRun(
            f"Rate limit retries exhausted after {_MAX_RETRIES} attempts"
        )
    return False


def notify_rate_limit(
    retry_state: RetryCallState, *, quiet: bool
) -> None:
    """Print rate limit wait notification to stderr.

    Input: retry_state - tenacity state; quiet - suppress output flag.
    Output: None. Side effect: prints to stderr unless quiet.
    """
    if quiet:
        return
    wait = _get_wait_from_state(retry_state)
    print(
        f"Rate limited. Waiting {wait}s before retrying...",
        file=sys.stderr,
    )


def inter_request_delay() -> None:
    """Apply 100ms delay between non-rate-limited API requests.

    Input: None.
    Output: None. Side effect: sleeps 100ms.
    """
    time.sleep(_INTER_REQUEST_DELAY)
