#!/usr/bin/env python3
"""Extract repo metadata from parsed soma init s-expression trees."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from find_stale_soma_inits.sexp_helpers import keyword_value, symbol_name

if TYPE_CHECKING:
    from find_stale_soma_inits.types import RepoInfo


def extract_repos(tree: list[Any], init_file: str) -> list[RepoInfo]:
    """Extract all repo entries from a parsed soma init file.

    Traverses use-package declarations and extracts :repo, :host,
    and :ref values from :ensure directives.

    Args:
        tree: Parsed s-expression tree from sexpdata.parse().
        init_file: The init file name (for RepoInfo metadata).

    Returns:
        List of RepoInfo dicts. May be empty if no :repo found.
    """
    results: list[RepoInfo] = []
    seen: set[tuple[str, str, str]] = set()
    for form in tree:
        if not isinstance(form, list) or len(form) < 2:
            continue
        if symbol_name(form[0]) != "use-package":
            continue
        repo = _extract_from_use_package(form, init_file)
        if repo is not None:
            key = (repo["owner"], repo["repo"], repo.get("ref", ""))
            if key not in seen:
                seen.add(key)
                results.append(repo)
    return results


def _extract_from_use_package(
    form: list[Any], init_file: str,
) -> RepoInfo | None:
    """Extract repo metadata from a single use-package form.

    Looks for an :ensure keyword whose value is a list containing
    :repo. Returns None if no :repo is found.

    Args:
        form: A use-package s-expression list.
        init_file: The init file name.

    Returns:
        RepoInfo dict, or None if no :repo found.
    """
    ensure_val = keyword_value(form, ":ensure")
    if not isinstance(ensure_val, list):
        return None
    return _build_repo_info(ensure_val, init_file)


def _build_repo_info(
    ensure_list: list[Any], init_file: str,
) -> RepoInfo | None:
    """Build a RepoInfo from an :ensure property list.

    Args:
        ensure_list: The list value of the :ensure keyword.
        init_file: The init file name.

    Returns:
        RepoInfo dict, or None if no :repo found.
    """
    repo_val = keyword_value(ensure_list, ":repo")
    if not isinstance(repo_val, str):
        return None
    parts = repo_val.split("/", 1)
    if len(parts) != 2:
        return None
    info: RepoInfo = {
        "owner": parts[0],
        "repo": parts[1],
        "init_file": init_file,
    }
    host_val = keyword_value(ensure_list, ":host")
    host_name = symbol_name(host_val)
    if host_name is not None:
        info["host"] = host_name
    ref_val = keyword_value(ensure_list, ":ref")
    if isinstance(ref_val, str):
        info["ref"] = ref_val
    return info
