#!/usr/bin/env python3
"""Tests for soma parser path traversal and error handling."""
from __future__ import annotations

import os
from typing import TYPE_CHECKING

import pytest
import sexpdata

from find_stale_soma_inits.exceptions import FileProcessingError
from find_stale_soma_inits.soma_extract import extract_repos
from find_stale_soma_inits.soma_parser import read_soma_init, resolve_init_path

if TYPE_CHECKING:
    from pathlib import Path


def test_path_traversal_dotdot_rejected(tmp_path: Path) -> None:
    """Symbol with '..' component raises FileProcessingError."""
    inits = tmp_path / "soma" / "inits"
    inits.mkdir(parents=True)
    with pytest.raises(FileProcessingError) as exc_info:
        resolve_init_path("../../../etc/passwd", str(tmp_path))
    assert "Path traversal" in exc_info.value.message


def test_path_traversal_symlink_rejected(tmp_path: Path) -> None:
    """Symlink pointing outside inits dir raises FileProcessingError."""
    inits = tmp_path / "soma" / "inits"
    inits.mkdir(parents=True)
    outside = tmp_path / "outside.el"
    outside.write_text("()", encoding="utf-8")
    link = inits / "evil-init.el"
    os.symlink(outside, link)
    with pytest.raises(FileProcessingError) as exc_info:
        resolve_init_path("evil-init", str(tmp_path))
    assert "Path traversal" in exc_info.value.message


def test_missing_init_file_raises(tmp_path: Path) -> None:
    """Missing init file raises FileProcessingError."""
    fake_path = tmp_path / "nonexistent.el"
    with pytest.raises(FileProcessingError) as exc_info:
        read_soma_init(fake_path, "nonexistent.el")
    assert "File not found" in exc_info.value.message


def test_oversized_init_file_raises(tmp_path: Path) -> None:
    """Init file exceeding 1 MB raises FileProcessingError."""
    big_file = tmp_path / "big.el"
    big_file.write_bytes(b";" * 1_000_001)
    with pytest.raises(FileProcessingError):
        read_soma_init(big_file, "big.el")


def test_parse_failure_raises(tmp_path: Path) -> None:
    """Malformed Elisp raises FileProcessingError."""
    bad_file = tmp_path / "bad.el"
    bad_file.write_text("(broken (", encoding="utf-8")
    with pytest.raises(FileProcessingError) as exc_info:
        read_soma_init(bad_file, "bad.el")
    assert "Parse error" in exc_info.value.message


def test_extract_repos_no_ref() -> None:
    """Repo with :host and :repo but no :ref preserves metadata."""
    content = '(use-package foo :ensure (:host github :repo "o/r"))'
    tree = sexpdata.parse(content)
    repos = extract_repos(tree, "test.el")
    assert len(repos) == 1
    assert repos[0]["owner"] == "o"
    assert repos[0]["host"] == "github"
    assert "ref" not in repos[0]


def test_extract_repos_no_host() -> None:
    """Repo with :repo but no :host preserves metadata."""
    content = '(use-package foo :ensure (:repo "o/r" :ref "abc"))'
    tree = sexpdata.parse(content)
    repos = extract_repos(tree, "test.el")
    assert len(repos) == 1
    assert "host" not in repos[0]


def test_extract_repos_gitlab_host() -> None:
    """Repo with :host gitlab preserves host without filtering."""
    content = '(use-package foo :ensure (:host gitlab :repo "o/r"))'
    tree = sexpdata.parse(content)
    repos = extract_repos(tree, "test.el")
    assert len(repos) == 1
    assert repos[0]["host"] == "gitlab"
