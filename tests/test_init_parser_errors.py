#!/usr/bin/env python3
"""Error case tests for init.el parsing."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

import pytest

from find_stale_soma_inits.init_extract import (
    extract_elpaca_repo,
    extract_soma_inits,
)
from find_stale_soma_inits.init_parser import read_init_el


def test_missing_init_el_exits(tmp_path: Path) -> None:
    """Missing init.el exits with code 1 and descriptive error."""
    with pytest.raises(SystemExit) as exc_info:
        read_init_el(str(tmp_path))
    assert exc_info.value.code == 1


def test_missing_init_el_error_includes_path(
    tmp_path: Path, capsys: pytest.CaptureFixture[str],
) -> None:
    """Missing init.el error message includes the expected path."""
    with pytest.raises(SystemExit):
        read_init_el(str(tmp_path))
    err = capsys.readouterr().err
    assert "init.el" in err
    assert str(tmp_path) in err


def test_oversized_init_el_exits(tmp_path: Path) -> None:
    """init.el exceeding 1 MB exits with code 1."""
    init_file = tmp_path / "init.el"
    init_file.write_bytes(b";" * (1_000_001))
    with pytest.raises(SystemExit) as exc_info:
        read_init_el(str(tmp_path))
    assert exc_info.value.code == 1


def test_sexpdata_parse_failure_exits(tmp_path: Path) -> None:
    """Malformed Elisp causes exit with code 1."""
    init_file = tmp_path / "init.el"
    init_file.write_text("(defvar broken (", encoding="utf-8")
    with pytest.raises(SystemExit) as exc_info:
        read_init_el(str(tmp_path))
    assert exc_info.value.code == 1


def test_missing_elpaca_order_exits(tmp_path: Path) -> None:
    """init.el without elpaca-order exits with code 1."""
    init_file = tmp_path / "init.el"
    init_file.write_text("(defvar soma-inits '(a))", encoding="utf-8")
    tree = read_init_el(str(tmp_path))
    with pytest.raises(SystemExit) as exc_info:
        extract_elpaca_repo(tree)
    assert exc_info.value.code == 1


def test_missing_soma_inits_exits(tmp_path: Path) -> None:
    """init.el without soma-inits exits with code 1."""
    init_file = tmp_path / "init.el"
    content = (
        "(defvar elpaca-order "
        "'(elpaca :repo \"https://github.com/o/r.git\" :ref \"abc\"))"
    )
    init_file.write_text(content, encoding="utf-8")
    tree = read_init_el(str(tmp_path))
    with pytest.raises(SystemExit) as exc_info:
        extract_soma_inits(tree)
    assert exc_info.value.code == 1


def test_missing_ref_returns_absent(tmp_path: Path) -> None:
    """elpaca-order with no :ref returns RepoInfo without ref key."""
    init_file = tmp_path / "init.el"
    content = (
        "(defvar elpaca-order "
        "'(elpaca :repo \"https://github.com/o/r.git\"))\n"
        "(defvar soma-inits '(a))"
    )
    init_file.write_text(content, encoding="utf-8")
    tree = read_init_el(str(tmp_path))
    info = extract_elpaca_repo(tree)
    assert "ref" not in info
