#!/usr/bin/env python3
"""Tests for soma init file discovery and repo extraction."""
from __future__ import annotations

from pathlib import Path

from find_stale_soma_inits.soma_extract import extract_repos
from find_stale_soma_inits.soma_parser import (
    read_soma_init,
    resolve_init_path,
)

TEST_EMACS_DIR = str(Path(__file__).parent / "data" / ".emacs.d")
TEST_INITS_DIR = Path(__file__).parent / "data" / ".emacs.d" / "soma" / "inits"


def test_resolve_init_path_finds_existing_file() -> None:
    """resolve_init_path returns a path to an existing file."""
    path = resolve_init_path("soma-rainbow-mode-init", TEST_EMACS_DIR)
    assert path.is_file()


def test_resolve_init_path_correct_filename() -> None:
    """resolve_init_path returns path ending with symbol.el."""
    path = resolve_init_path("soma-rainbow-mode-init", TEST_EMACS_DIR)
    assert path.name == "soma-rainbow-mode-init.el"


def test_read_soma_init_parses_successfully() -> None:
    """read_soma_init returns a parsed s-expression tree."""
    path = resolve_init_path("soma-rainbow-mode-init", TEST_EMACS_DIR)
    tree = read_soma_init(path, "soma-rainbow-mode-init.el")
    assert isinstance(tree, list)
    assert len(tree) > 0


def test_extract_repos_yields_expected_repo() -> None:
    """Repo extraction from test init file yields correct OWNER/REPO."""
    path = resolve_init_path("soma-rainbow-mode-init", TEST_EMACS_DIR)
    tree = read_soma_init(path, "soma-rainbow-mode-init.el")
    repos = extract_repos(tree, "soma-rainbow-mode-init.el")
    assert len(repos) == 1
    assert repos[0]["owner"] == "emacs-packages"
    assert repos[0]["repo"] == "rainbow-mode"


def test_extract_repos_yields_github_host() -> None:
    """Repo extraction returns host as 'github'."""
    path = resolve_init_path("soma-rainbow-mode-init", TEST_EMACS_DIR)
    tree = read_soma_init(path, "soma-rainbow-mode-init.el")
    repos = extract_repos(tree, "soma-rainbow-mode-init.el")
    assert repos[0]["host"] == "github"


def test_extract_repos_yields_ref() -> None:
    """Repo extraction returns the expected :ref SHA."""
    path = resolve_init_path("soma-rainbow-mode-init", TEST_EMACS_DIR)
    tree = read_soma_init(path, "soma-rainbow-mode-init.el")
    repos = extract_repos(tree, "soma-rainbow-mode-init.el")
    expected = "a8a8e2007148e3ab6d8bd332988d52e46fdc6657"
    assert repos[0]["ref"] == expected


def test_extract_repos_deduplicates_same_repo() -> None:
    """Three use-package forms referencing the same (owner, repo, ref)
    should produce exactly one RepoInfo entry."""
    path = resolve_init_path(
        "soma-ivy-counsel-and-swiper-init", TEST_EMACS_DIR,
    )
    tree = read_soma_init(path, "soma-ivy-counsel-and-swiper-init.el")
    repos = extract_repos(tree, "soma-ivy-counsel-and-swiper-init.el")
    assert len(repos) == 1
    assert repos[0]["owner"] == "emacs-packages"
    assert repos[0]["repo"] == "swiper"
    assert repos[0]["ref"] == "e33b028ed4b1258a211c87fd5fe801bed25de429"
