#!/usr/bin/env python3
"""Tests for low-level response validation checks."""
from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from find_stale_soma_inits.exceptions import APIError
from find_stale_soma_inits.response_checks import read_body


def test_streaming_body_exceeds_limit() -> None:
    """Response body exceeding 10 MB during streaming raises APIError."""
    chunk = b"x" * 1024 * 1024
    resp = MagicMock()
    resp.url = "https://api.github.com/test"
    resp.iter_content.return_value = iter([chunk] * 11)
    with pytest.raises(APIError, match="exceeded 10 MB"):
        read_body(resp)
