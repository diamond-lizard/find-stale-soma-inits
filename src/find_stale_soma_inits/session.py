#!/usr/bin/env python3
"""GitHub API session setup with ETag-based caching and URL tracking."""
from __future__ import annotations

import hashlib
import os
import stat
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from requests import Response

from requests_cache import CachedSession

from find_stale_soma_inits.auth import GitHubAuth

_CACHE_SUBDIR = "find-stale-soma-inits/etags"
_HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "find-stale-soma-inits",
}


def compute_cache_path(emacs_dir: str) -> Path:
    """Compute the SQLite cache database path.

    Path: $XDG_CACHE_HOME/find-stale-soma-inits/etags/<hash>.sqlite
    Falls back to ~/.cache/... when XDG_CACHE_HOME is not set.
    Hash is first 16 chars of SHA-256 hex digest of resolved emacs_dir.

    Input: emacs_dir - the --emacs-dir CLI argument.
    Output: Path to the SQLite cache database file.
    """
    resolved = str(Path(emacs_dir).expanduser().resolve())
    digest = hashlib.sha256(resolved.encode("utf-8")).hexdigest()[:16]
    cache_home = os.environ.get("XDG_CACHE_HOME") or str(
        Path.home() / ".cache"
    )
    return Path(cache_home) / _CACHE_SUBDIR / f"{digest}.sqlite"


def _ensure_cache_dir(cache_path: Path) -> None:
    """Create cache directory with mode 0700 if it does not exist.

    Input: cache_path - full path to the SQLite database file.
    Output: None. Side effect: directory created with restricted perms.
    """
    cache_dir = cache_path.parent
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.chmod(stat.S_IRWXU)


def _secure_db_file(cache_path: Path) -> None:
    """Set SQLite database file permissions to 0600.

    Input: cache_path - full path to the SQLite database file.
    Output: None. Side effect: file permissions set if file exists.
    """
    if cache_path.exists():
        cache_path.chmod(stat.S_IRUSR | stat.S_IWUSR)


def create_session(
    token: str, emacs_dir: str
) -> tuple[CachedSession, set[str]]:
    """Create a CachedSession with auth, headers, and URL tracking.

    Configures SQLite-backed ETag caching with expire_after=0 to force
    revalidation. Registers a response hook to track accessed URLs.

    Input: token - GitHub API token; emacs_dir - Emacs config directory.
    Output: (session, urls_accessed) for API use and cache cleanup.
    """
    cache_path = compute_cache_path(emacs_dir)
    _ensure_cache_dir(cache_path)
    auth = GitHubAuth(token)
    session = CachedSession(
        cache_name=str(cache_path),
        backend="sqlite",
        expire_after=0,
    )
    session.auth = auth
    session.headers.update(_HEADERS)
    _secure_db_file(cache_path)
    urls_accessed: set[str] = set()

    def _track_url(response: Response, **kwargs: object) -> None:
        urls_accessed.add(response.url)

    session.hooks["response"].append(_track_url)
    return session, urls_accessed
