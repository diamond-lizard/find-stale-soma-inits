#!/usr/bin/env python3
"""S-expression traversal helpers for sexpdata structures."""
from __future__ import annotations

import sys
from typing import Any, NoReturn

import sexpdata


def symbol_name(obj: Any) -> str | None:
    """Return the name of a sexpdata Symbol, or None if not a Symbol.

    Args:
        obj: Any value from a parsed s-expression.

    Returns:
        The symbol name string, or None.
    """
    if isinstance(obj, sexpdata.Symbol):
        result: str = obj.value()
        return result
    return None


def keyword_value(items: list[Any], keyword: str) -> Any:
    """Find the value following a keyword symbol in a property list.

    Searches for a Symbol matching keyword (e.g. ':repo') and
    returns the next element.

    Args:
        items: A flat list of alternating keyword-value pairs.
        keyword: The keyword to search for (e.g. ':repo').

    Returns:
        The value following the keyword, or None if not found.
    """
    for i, item in enumerate(items):
        if symbol_name(item) == keyword and i + 1 < len(items):
            return items[i + 1]
    return None


def unwrap_quoted(obj: Any) -> list[Any]:
    """Unwrap a sexpdata Quoted value to get the inner list.

    Args:
        obj: A Quoted or list value from sexpdata.

    Returns:
        The inner list if Quoted, otherwise the object as-is.
    """
    if isinstance(obj, sexpdata.Quoted):
        return obj.x  # type: ignore[no-any-return]
    if isinstance(obj, list):
        return obj
    return [obj]


def extract_symbol_list(obj: Any) -> list[str]:
    """Extract a list of symbol names from a quoted list.

    Args:
        obj: A Quoted or list containing Symbol values.

    Returns:
        List of symbol name strings.
    """
    items = unwrap_quoted(obj)
    result: list[str] = []
    for item in items:
        name = symbol_name(item)
        if name is not None:
            result.append(name)
    return result


def exit_error(message: str) -> NoReturn:
    """Print an error message to stderr and exit with code 1.

    Args:
        message: The error message to print.
    """
    print(f"Error: {message}", file=sys.stderr)
    sys.exit(1)
