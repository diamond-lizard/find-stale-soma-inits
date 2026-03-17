#!/usr/bin/env python3
"""Parsing of init.el to extract elpaca-order and soma-inits data."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import sexpdata

from find_stale_soma_inits.elisp import strip_comments


MAX_INIT_SIZE = 1_000_000


def read_init_el(emacs_dir: str) -> list[Any]:
    """Read and parse init.el from the given Emacs directory.

    Checks that init.el exists and is under 1 MB, strips Elisp
    comments, then parses the result with sexpdata.

    Args:
        emacs_dir: Path to the Emacs configuration directory.

    Returns:
        The parsed s-expression tree as a list of top-level forms.
    """
    init_path = Path(emacs_dir).expanduser() / "init.el"
    _check_init_exists(init_path)
    _check_init_size(init_path)
    content = init_path.read_text(encoding="utf-8", errors="replace")
    cleaned = strip_comments(content)
    return _parse_sexp(cleaned, init_path)


def _check_init_exists(init_path: Path) -> None:
    """Exit with error if init.el does not exist.

    Args:
        init_path: Full path to init.el.
    """
    if not init_path.is_file():
        print(f"Error: init.el not found at {init_path}", file=sys.stderr)
        sys.exit(1)


def _check_init_size(init_path: Path) -> None:
    """Exit with error if init.el exceeds the size limit.

    Args:
        init_path: Full path to init.el.
    """
    size = init_path.stat().st_size
    if size > MAX_INIT_SIZE:
        print(
            f"Error: init.el exceeds 1 MB ({size} bytes): {init_path}",
            file=sys.stderr,
        )
        sys.exit(1)


def _parse_sexp(content: str, init_path: Path) -> list[Any]:
    """Parse Elisp content with sexpdata, exiting on failure.

    Args:
        content: Comment-stripped Elisp source text.
        init_path: Path to init.el (for error messages).

    Returns:
        Parsed s-expression tree.
    """
    try:
        return sexpdata.parse(content)  # type: ignore[no-any-return]
    except Exception as exc:
        print(
            f"Error: failed to parse init.el at {init_path}: {exc}",
            file=sys.stderr,
        )
        sys.exit(1)
