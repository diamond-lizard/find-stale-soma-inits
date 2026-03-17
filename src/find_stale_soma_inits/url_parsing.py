#!/usr/bin/env python3
"""URL parsing utilities for extracting repo metadata from URLs."""
from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import urlparse

from find_stale_soma_inits.sexp_helpers import exit_error

if TYPE_CHECKING:
    from find_stale_soma_inits.types import RepoInfo


def parse_repo_url(url: str, ref: str | None) -> RepoInfo:
    """Parse a repo URL into a RepoInfo.

    For GitHub URLs, extracts OWNER/REPO and sets host to 'github'.
    For non-GitHub URLs, sets host to the lowercased hostname.

    Args:
        url: Full repository URL (e.g. https://github.com/owner/repo.git).
        ref: The pinned :ref SHA, or None if absent.

    Returns:
        RepoInfo with extracted metadata.
    """
    parsed = urlparse(url)
    hostname = (parsed.hostname or "").lower()
    path = parsed.path.strip("/")
    if path.endswith(".git"):
        path = path[:-4]
    parts = path.split("/", 1)
    if len(parts) != 2 or not parts[0] or not parts[1]:
        exit_error(f"cannot extract OWNER/REPO from URL: {url}")
    host = "github" if hostname == "github.com" else hostname
    return _build_repo_info(parts, host, ref)


def _build_repo_info(
    parts: list[str], host: str, ref: str | None,
) -> RepoInfo:
    """Build a RepoInfo dict from parsed URL components.

    Args:
        parts: Two-element list of [owner, repo].
        host: Normalised host string.
        ref: Optional pinned SHA.

    Returns:
        RepoInfo dict.
    """
    info: RepoInfo = {
        "owner": parts[0],
        "repo": parts[1],
        "init_file": "init.el",
        "host": host,
    }
    if ref is not None:
        info["ref"] = ref
    return info
