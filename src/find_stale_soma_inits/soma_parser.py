#!/usr/bin/env python3
"""Discovery and parsing of soma init .el files."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import sexpdata

from find_stale_soma_inits.elisp import strip_comments
from find_stale_soma_inits.exceptions import FileProcessingError

MAX_INIT_FILE_SIZE = 1_000_000


def resolve_init_path(symbol: str, emacs_dir: str) -> Path:
    """Construct and validate the file path for a soma-init symbol.

    Resolves symlinks and checks the path stays within the inits dir.

    Args:
        symbol: The soma-init symbol name (e.g. 'soma-magit-init').
        emacs_dir: Path to the Emacs configuration directory.

    Returns:
        The resolved Path to the init file.

    Raises:
        FileProcessingError: If the resolved path escapes the inits dir.
    """
    init_file = f"{symbol}.el"
    inits_dir = Path(emacs_dir).expanduser() / "soma" / "inits"
    file_path = inits_dir / init_file
    resolved_dir = inits_dir.resolve()
    resolved_file = file_path.resolve()
    if not _is_within(resolved_file, resolved_dir):
        raise FileProcessingError(
            init_file, f"Path traversal detected: {file_path}",
        )
    return resolved_file


def read_soma_init(path: Path, init_file: str) -> list[Any]:
    """Read and parse a single soma init file.

    Checks existence, file size, strips comments, and parses with
    sexpdata.

    Args:
        path: Resolved path to the .el file.
        init_file: The init file name (for error messages).

    Returns:
        Parsed s-expression tree.
    """
    if not path.is_file():
        raise FileProcessingError(init_file, "File not found")
    size = path.stat().st_size
    if size > MAX_INIT_FILE_SIZE:
        raise FileProcessingError(
            init_file, f"File exceeds 1 MB ({size} bytes)",
        )
    content = path.read_text(encoding="utf-8", errors="replace")
    cleaned = strip_comments(content)
    return _parse_sexp(cleaned, init_file)


def _is_within(child: Path, parent: Path) -> bool:
    """Check whether child is within or equal to parent directory.

    Args:
        child: Resolved child path.
        parent: Resolved parent directory path.

    Returns:
        True if child is within parent.
    """
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def _parse_sexp(content: str, init_file: str) -> list[Any]:
    """Parse Elisp content, raising FileProcessingError on failure.

    Args:
        content: Comment-stripped Elisp source.
        init_file: Init file name (for error messages).

    Returns:
        Parsed s-expression tree.
    """
    try:
        return sexpdata.parse(content)  # type: ignore[no-any-return]
    except Exception as exc:
        raise FileProcessingError(
            init_file, f"Parse error: {exc}",
        ) from exc
