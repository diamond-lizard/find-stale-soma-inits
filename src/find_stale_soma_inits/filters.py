#!/usr/bin/env python3
"""Pre-API-call filtering for repo metadata completeness and host compatibility."""
from __future__ import annotations

from typing import TYPE_CHECKING

from find_stale_soma_inits.exceptions import SkipRepo

if TYPE_CHECKING:
    from find_stale_soma_inits.types import RepoInfo


def check_host_is_github(repo: RepoInfo) -> None:
    """Check that the repo's host is GitHub.

    Raises SkipRepo if host is missing or non-GitHub.

    Input: A RepoInfo TypedDict with optional 'host' field.
    Output: None on success; raises SkipRepo on failure.
    """
    host = repo.get("host")
    if host is None:
        raise SkipRepo(
            reason="no :host specified",
            is_warning=True,
        )
    if host.lower() != "github":
        raise SkipRepo(
            reason=f"non-GitHub host: {host}",
            is_warning=False,
        )


def check_has_ref(repo: RepoInfo) -> None:
    """Check that the repo has a :ref value.

    Raises SkipRepo if ref is absent.

    Input: A RepoInfo TypedDict with optional 'ref' field.
    Output: None on success; raises SkipRepo on failure.
    """
    if not repo.get("ref"):
        raise SkipRepo(
            reason="no :ref specified",
            is_warning=True,
        )
