#!/usr/bin/env python3
"""Tests for cache maintenance: cleanup of stale cache entries."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

from requests import Request
from requests_cache import CachedSession
from requests_cache.models.request import CachedRequest
from requests_cache.models.response import CachedResponse

from find_stale_soma_inits.cache import cleanup_cache


def _make_session(tmp_path: Path) -> CachedSession:
    """Create a CachedSession backed by a temporary SQLite database.

    Input: tmp_path - temporary directory for the database.
    Output: A CachedSession with SQLite backend.
    """
    db_path = str(tmp_path / "test_cache")
    return CachedSession(cache_name=db_path, backend="sqlite")


def _seed_url(session: CachedSession, url: str) -> None:
    """Seed a synthetic cache entry for the given URL.

    Input: session - the CachedSession; url - URL to cache.
    Output: None. Side effect: entry added to cache.
    """
    prep = Request("GET", url).prepare()
    cached_req = CachedRequest.from_request(prep)
    resp = CachedResponse(status_code=200, url=url, request=cached_req)
    session.cache.save_response(resp)


def test_stale_entries_removed(tmp_path: Path) -> None:
    """Stale entries (URLs not in current run) are removed."""
    session = _make_session(tmp_path)
    _seed_url(session, "https://api.github.com/repos/a/b")
    _seed_url(session, "https://api.github.com/repos/c/d")
    _seed_url(session, "https://api.github.com/repos/e/f")
    accessed = {"https://api.github.com/repos/a/b"}
    cleanup_cache(session, accessed)
    cached = set(session.cache.urls())
    assert "https://api.github.com/repos/a/b" in cached
    assert "https://api.github.com/repos/c/d" not in cached
    assert "https://api.github.com/repos/e/f" not in cached


def test_non_stale_entries_preserved(tmp_path: Path) -> None:
    """Non-stale entries (URLs in current run) are preserved."""
    session = _make_session(tmp_path)
    url_a = "https://api.github.com/repos/a/b"
    url_b = "https://api.github.com/repos/c/d"
    _seed_url(session, url_a)
    _seed_url(session, url_b)
    accessed = {url_a, url_b}
    cleanup_cache(session, accessed)
    cached = set(session.cache.urls())
    assert url_a in cached
    assert url_b in cached


def test_empty_url_set_removes_all(tmp_path: Path) -> None:
    """An empty current-run URL set removes all entries."""
    session = _make_session(tmp_path)
    _seed_url(session, "https://api.github.com/repos/a/b")
    _seed_url(session, "https://api.github.com/repos/c/d")
    accessed: set[str] = set()
    cleanup_cache(session, accessed)
    cached = set(session.cache.urls())
    assert len(cached) == 0
