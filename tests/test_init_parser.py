#!/usr/bin/env python3
"""Tests for init.el parsing: elpaca-order and soma-inits extraction."""
from __future__ import annotations

from pathlib import Path

from find_stale_soma_inits.init_extract import (
    extract_elpaca_repo,
    extract_soma_inits,
)
from find_stale_soma_inits.init_parser import read_init_el

TEST_EMACS_DIR = str(Path(__file__).parent / "data" / ".emacs.d")


def test_read_init_el_returns_parsed_tree() -> None:
    """read_init_el returns a non-empty list of parsed forms."""
    tree = read_init_el(TEST_EMACS_DIR)
    assert isinstance(tree, list)
    assert len(tree) > 0


def test_extract_elpaca_repo_url() -> None:
    """Elpaca bootstrap repo URL is correctly extracted."""
    tree = read_init_el(TEST_EMACS_DIR)
    info = extract_elpaca_repo(tree)
    assert info["owner"] == "emacs-packages"
    assert info["repo"] == "elpaca"


def test_extract_elpaca_repo_host() -> None:
    """Elpaca bootstrap host is normalised to 'github'."""
    tree = read_init_el(TEST_EMACS_DIR)
    info = extract_elpaca_repo(tree)
    assert info["host"] == "github"


def test_extract_elpaca_repo_ref() -> None:
    """Elpaca bootstrap :ref SHA is correctly extracted."""
    tree = read_init_el(TEST_EMACS_DIR)
    info = extract_elpaca_repo(tree)
    assert info["ref"] == "5543a4f0019edefe9d7f6697d551276d1ed2b28c"


def test_extract_elpaca_repo_init_file() -> None:
    """Elpaca bootstrap init_file is set to 'init.el'."""
    tree = read_init_el(TEST_EMACS_DIR)
    info = extract_elpaca_repo(tree)
    assert info["init_file"] == "init.el"


def test_extract_soma_inits_contains_known_symbol() -> None:
    """soma-inits list contains the known test symbol."""
    tree = read_init_el(TEST_EMACS_DIR)
    inits = extract_soma_inits(tree)
    assert "soma-rainbow-mode-init" in inits


def test_extract_soma_inits_returns_list() -> None:
    """soma-inits extraction returns a list of strings."""
    tree = read_init_el(TEST_EMACS_DIR)
    inits = extract_soma_inits(tree)
    assert isinstance(inits, list)
    assert all(isinstance(s, str) for s in inits)
