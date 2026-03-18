#!/usr/bin/env python3
"""Tests for tenacity retry callbacks and inter-request delay."""
from __future__ import annotations

import time
from unittest.mock import MagicMock

import pytest
from requests import Response
from tenacity import RetryCallState, Retrying, retry_if_exception_type

from find_stale_soma_inits.exceptions import AbortRun, RateLimited
from find_stale_soma_inits.retry import (
    inter_request_delay,
    rate_limit_stop,
    rate_limit_wait,
)


def _make_retry_state(
    attempt: int, headers: dict[str, str] | None = None,
) -> RetryCallState:
    """Build a mock RetryCallState with a RateLimited 429 response."""
    resp = Response()
    resp.status_code = 429
    if headers:
        resp.headers.update(headers)
    state = MagicMock(spec=RetryCallState)
    state.attempt_number = attempt
    state.outcome = MagicMock()
    state.outcome.exception.return_value = RateLimited(response=resp)
    return state


def test_rate_limit_wait_first_retry() -> None:
    """First retry uses header-derived wait time."""
    state = _make_retry_state(1, {"retry-after": "30"})
    assert rate_limit_wait(state) == 30


def test_rate_limit_wait_exponential_backoff() -> None:
    """Subsequent retries use max(header, doubled previous)."""
    state = _make_retry_state(1, {"retry-after": "10"})
    first_wait = rate_limit_wait(state)
    state.attempt_number = 2
    state._prev_wait = first_wait
    second_wait = rate_limit_wait(state)
    assert second_wait == max(10, first_wait * 2)


def test_rate_limit_stop_within_limit() -> None:
    """Does not stop when under 10 retries."""
    state = _make_retry_state(5)
    assert rate_limit_stop(state) is False


def test_rate_limit_stop_aborts_after_10() -> None:
    """Raises AbortRun after 10 retries."""
    state = _make_retry_state(11)
    with pytest.raises(AbortRun, match="10 attempts"):
        rate_limit_stop(state)


def test_abort_via_tenacity() -> None:
    """Simulate 10+ RateLimited exceptions; AbortRun is raised."""
    resp = Response()
    resp.status_code = 429
    resp.headers["retry-after"] = "0"

    def always_rate_limited() -> None:
        raise RateLimited(response=resp)

    retryer = Retrying(
        retry=retry_if_exception_type(RateLimited),
        wait=rate_limit_wait,
        stop=rate_limit_stop,
        sleep=lambda _: None,
        reraise=True,
    )
    with pytest.raises(AbortRun):
        retryer(always_rate_limited)


def test_inter_request_delay_sleeps() -> None:
    """inter_request_delay sleeps approximately 100ms."""
    start = time.monotonic()
    inter_request_delay()
    elapsed = time.monotonic() - start
    assert 0.08 <= elapsed <= 0.3
