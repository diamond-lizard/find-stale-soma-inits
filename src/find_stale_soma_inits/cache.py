#!/usr/bin/env python3
"""Cache maintenance: cleanup of stale cache entries after a run."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from requests_cache import CachedSession


def cleanup_cache(
    session: CachedSession, urls_accessed: set[str],
) -> None:
    """Delete cache entries for URLs not accessed in the current run.

    Compares cached URLs against the set of URLs accessed during
    processing. Removes entries whose URLs are not in the set.
    Must not be called on interrupted runs.

    Input: session - the CachedSession with SQLite backend;
           urls_accessed - URLs accessed during this run.
    Output: None. Side effect: stale entries removed from cache.
    """
    cached_urls = set(session.cache.urls())
    stale_urls = cached_urls - urls_accessed
    if stale_urls:
        session.cache.delete(urls=stale_urls)
