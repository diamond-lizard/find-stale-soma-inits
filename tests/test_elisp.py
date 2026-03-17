#!/usr/bin/env python3
"""Tests for Elisp comment stripping."""
from __future__ import annotations

from find_stale_soma_inits.elisp import strip_comments


def test_full_line_comment_removed() -> None:
    """Full-line comments are removed entirely."""
    assert strip_comments(";; this is a comment") == ""


def test_inline_comment_removed() -> None:
    """Inline comments are stripped from end of line."""
    assert strip_comments('(setq x 1) ; set x') == "(setq x 1)"


def test_semicolon_in_string_preserved() -> None:
    """Semicolons inside double-quoted strings are not treated as comments."""
    line = '(setq x "hello; world")'
    assert strip_comments(line) == line


def test_escaped_quote_in_string() -> None:
    """Escaped quotes inside strings do not end the string."""
    line = r'(setq x "say \"hi;\" ok")'
    assert strip_comments(line) == line


def test_no_comments_unchanged() -> None:
    """Content with no comments passes through unchanged."""
    line = "(defvar my-var 42)"
    assert strip_comments(line) == line


def test_empty_input() -> None:
    """Empty input returns empty output."""
    assert strip_comments("") == ""


def test_whitespace_before_semicolon_is_full_line() -> None:
    """Lines with only whitespace before ; are full-line comments."""
    assert strip_comments("   ;; indented comment") == ""


def test_multiline_mixed() -> None:
    """Multiple lines with mixed comments and code."""
    content = ";; header\n(setq x 1) ; inline\n(setq y 2)"
    result = strip_comments(content)
    assert result == "\n(setq x 1)\n(setq y 2)"
