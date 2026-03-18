#!/usr/bin/env python3
"""Tests for GitHub API session setup and cache paths."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pytest

from find_stale_soma_inits.auth import GitHubAuth
from find_stale_soma_inits.session import compute_cache_path, create_session


def test_cache_path_default(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Cache path falls back to ~/.cache when XDG_CACHE_HOME is unset."""
    monkeypatch.delenv("XDG_CACHE_HOME", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    result = compute_cache_path(str(tmp_path / "emacs"))
    assert str(result).startswith(str(tmp_path / ".cache"))
    assert "find-stale-soma-inits/etags/" in str(result)
    assert result.suffix == ".sqlite"


def test_cache_path_xdg(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Cache path uses XDG_CACHE_HOME when set."""
    xdg = tmp_path / "xdg-cache"
    monkeypatch.setenv("XDG_CACHE_HOME", str(xdg))
    result = compute_cache_path(str(tmp_path / "emacs"))
    assert str(result).startswith(str(xdg))


def test_different_emacs_dirs_differ(tmp_path: Path) -> None:
    """Different emacs-dir values produce different cache paths."""
    p1 = compute_cache_path(str(tmp_path / "dir1"))
    p2 = compute_cache_path(str(tmp_path / "dir2"))
    assert p1 != p2


def test_cache_path_hash_is_16_chars(tmp_path: Path) -> None:
    """Hash component is first 16 chars of SHA-256 hex digest."""
    emacs = str(tmp_path / "emacs")
    resolved = str(Path(emacs).expanduser().resolve())
    expected = hashlib.sha256(resolved.encode("utf-8")).hexdigest()[:16]
    result = compute_cache_path(emacs)
    assert result.stem == expected


def test_session_headers(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Created session has correct headers."""
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    session, _ = create_session("test-token", str(tmp_path / "emacs"))
    assert session.headers["Accept"] == "application/vnd.github+json"
    assert session.headers["X-GitHub-Api-Version"] == "2022-11-28"
    assert session.headers["User-Agent"] == "find-stale-soma-inits"
    session.close()


def test_session_auth_type(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Created session uses GitHubAuth."""
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    session, _ = create_session("test-token", str(tmp_path / "emacs"))
    assert isinstance(session.auth, GitHubAuth)
    session.close()


def test_session_expire_after(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Created session has expire_after=0."""
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    session, _ = create_session("test-token", str(tmp_path / "emacs"))
    assert session.settings.expire_after == 0
    session.close()


def test_url_tracking_set(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Response hook returns an empty set initially."""
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    _, urls = create_session("test-token", str(tmp_path / "emacs"))
    assert isinstance(urls, set)
    assert len(urls) == 0
