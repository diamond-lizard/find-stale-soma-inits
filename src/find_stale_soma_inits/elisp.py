#!/usr/bin/env python3
"""Elisp comment stripping for .el file preprocessing."""
from __future__ import annotations


def strip_comments(content: str) -> str:
    """Remove Elisp comments from source content.

    Strips full-line comments (first non-whitespace is ';') and inline
    comments (unquoted ';' to end of line). Preserves semicolons inside
    double-quoted string literals, handling escaped quotes.

    Args:
        content: Raw Elisp source text.

    Returns:
        The content with all comments removed.
    """
    return "\n".join(_strip_line(line) for line in content.split("\n"))


def _strip_line(line: str) -> str:
    """Strip comment from a single line of Elisp source.

    Args:
        line: A single line of Elisp text (no newline).

    Returns:
        The line with any comment removed, or empty for full-line comments.
    """
    stripped = line.lstrip()
    if stripped.startswith(";"):
        return ""
    return _remove_inline_comment(line)


def _remove_inline_comment(line: str) -> str:
    """Remove an inline comment from a line, respecting string literals.

    Scans character by character, tracking whether we are inside a
    double-quoted string. Semicolons inside strings are preserved.

    Args:
        line: A single line of Elisp text.

    Returns:
        The line truncated at the first unquoted semicolon, or unchanged.
    """
    in_string = False
    i = 0
    while i < len(line):
        ch = line[i]
        if in_string:
            if ch == "\\" and i + 1 < len(line):
                i += 2
                continue
            if ch == '"':
                in_string = False
        else:
            if ch == '"':
                in_string = True
            elif ch == ";":
                return line[:i].rstrip()
        i += 1
    return line
