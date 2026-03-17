#!/usr/bin/env python3
"""Extract elpaca-order and soma-inits from parsed init.el s-expressions."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from find_stale_soma_inits.sexp_helpers import (
    exit_error,
    extract_symbol_list,
    keyword_value,
    symbol_name,
    unwrap_quoted,
)
from find_stale_soma_inits.url_parsing import parse_repo_url

if TYPE_CHECKING:
    from find_stale_soma_inits.types import RepoInfo


def extract_elpaca_repo(tree: list[Any]) -> RepoInfo:
    """Extract the elpaca bootstrap repo from the parsed init.el tree.

    Finds the elpaca-order defvar, extracts :repo URL and :ref SHA.
    For GitHub URLs, normalises host to 'github' and extracts OWNER/REPO.

    Args:
        tree: Parsed s-expression tree from sexpdata.parse().

    Returns:
        RepoInfo with owner, repo, host, init_file, and optional ref.
    """
    order_list = _find_elpaca_order(tree)
    repo_url = keyword_value(order_list, ":repo")
    if not isinstance(repo_url, str):
        exit_error("elpaca-order has no :repo value")
    ref = keyword_value(order_list, ":ref")
    ref_str = ref if isinstance(ref, str) else None
    return parse_repo_url(repo_url, ref_str)


def extract_soma_inits(tree: list[Any]) -> list[str]:
    """Extract the soma-inits symbol list from the parsed init.el tree.

    Finds the defvar for soma-inits and returns the symbol names.

    Args:
        tree: Parsed s-expression tree from sexpdata.parse().

    Returns:
        List of soma-init symbol name strings.
    """
    for form in tree:
        if not isinstance(form, list) or len(form) < 3:
            continue
        if symbol_name(form[0]) != "defvar":
            continue
        if symbol_name(form[1]) != "soma-inits":
            continue
        return extract_symbol_list(form[2])
    exit_error("soma-inits list not found in init.el")


def _find_elpaca_order(tree: list[Any]) -> list[Any]:
    """Find the elpaca-order property list in the tree.

    Args:
        tree: Parsed s-expression tree.

    Returns:
        The property list from the elpaca-order value.
    """
    for form in tree:
        if not isinstance(form, list) or len(form) < 3:
            continue
        if symbol_name(form[0]) != "defvar":
            continue
        if symbol_name(form[1]) != "elpaca-order":
            continue
        return unwrap_quoted(form[2])
    exit_error("elpaca-order not found in init.el")

