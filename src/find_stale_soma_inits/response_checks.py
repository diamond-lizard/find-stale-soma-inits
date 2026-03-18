#!/usr/bin/env python3
"""Validation checks for GitHub API response processing."""
from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import urlparse

if TYPE_CHECKING:
    from requests import Response

from find_stale_soma_inits.exceptions import APIError

_MAX_RESPONSE_SIZE = 10 * 1024 * 1024  # 10 MB
_CHUNK_SIZE = 8192


def extract_host(response: Response) -> str:
    """Extract hostname from a response URL.

    Input: response - a requests.Response object.
    Output: the hostname string, or 'unknown' if not parseable.
    """
    return urlparse(response.url).hostname or "unknown"


def check_content_length(response: Response) -> None:
    """Reject responses whose Content-Length exceeds 10 MB.

    Input: response - a requests.Response with headers.
    Output: None. Raises APIError if Content-Length exceeds limit.
    """
    length = response.headers.get("Content-Length")
    if length is not None and int(length) > _MAX_RESPONSE_SIZE:
        raise APIError(
            f"Response too large: {length} bytes",
            host=extract_host(response),
        )


def check_content_type(response: Response) -> None:
    """Reject responses whose Content-Type does not indicate JSON.

    Input: response - a requests.Response with headers.
    Output: None. Raises APIError if Content-Type is not JSON.
    """
    content_type = response.headers.get("Content-Type", "")
    if "json" not in content_type.lower():
        raise APIError(
            f"Expected JSON Content-Type, got: {content_type}",
            host=extract_host(response),
        )


def read_body(response: Response) -> bytes:
    """Stream response body, enforcing 10 MB size limit.

    Input: response - a requests.Response to stream.
    Output: accumulated response body as bytes.
    Raises APIError if body exceeds 10 MB during streaming.
    """
    chunks: list[bytes] = []
    total = 0
    for chunk in response.iter_content(chunk_size=_CHUNK_SIZE):
        total += len(chunk)
        if total > _MAX_RESPONSE_SIZE:
            raise APIError(
                "Response exceeded 10 MB during streaming",
                host=extract_host(response),
            )
        chunks.append(chunk)
    return b"".join(chunks)
