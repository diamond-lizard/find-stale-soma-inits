#!/usr/bin/env python3
"""Tests for output sorting and assembly."""
from __future__ import annotations

from find_stale_soma_inits.output import (
    make_api_error_entry,
    make_file_error_entry,
    make_stale_result,
)
from find_stale_soma_inits.output_assembly import assemble_output


def test_results_sorted_by_init_file() -> None:
    """Results are sorted by init_file."""
    r1 = make_stale_result("z-init.el", "o", "r", "sha1")
    r2 = make_stale_result("a-init.el", "o", "r", "sha2")
    output = assemble_output([r1, r2], [])
    assert output["results"][0]["init_file"] == "a-init.el"
    assert output["results"][1]["init_file"] == "z-init.el"


def test_results_sorted_by_owner_repo_within_init_file() -> None:
    """Within same init_file, results sorted by OWNER/REPO."""
    r1 = make_stale_result("init.el", "zowner", "repo", "sha1")
    r2 = make_stale_result("init.el", "aowner", "repo", "sha2")
    output = assemble_output([r1, r2], [])
    assert "aowner" in output["results"][0]["repo_url"]
    assert "zowner" in output["results"][1]["repo_url"]


def test_elpaca_bootstrap_sorts_under_init_el() -> None:
    """Elpaca bootstrap repo uses init.el and sorts correctly."""
    r1 = make_stale_result("soma-z-init.el", "o", "r", "sha1")
    r2 = make_stale_result("init.el", "o", "r", "sha2")
    output = assemble_output([r1, r2], [])
    assert output["results"][0]["init_file"] == "init.el"
    assert output["results"][1]["init_file"] == "soma-z-init.el"


def test_errors_sorted_by_init_file() -> None:
    """Errors are sorted by init_file."""
    e1 = make_file_error_entry("z-init.el", "err1")
    e2 = make_file_error_entry("a-init.el", "err2")
    output = assemble_output([], [e1, e2])
    assert output["errors"][0]["init_file"] == "a-init.el"
    assert output["errors"][1]["init_file"] == "z-init.el"


def test_file_errors_sort_before_repo_errors_same_init() -> None:
    """File-level errors sort before repo-level errors."""
    e_file = make_file_error_entry("soma-a-init.el", "parse error")
    e_api = make_api_error_entry("soma-a-init.el", "o", "r", "timeout")
    output = assemble_output([], [e_api, e_file])
    assert "repo_url" not in output["errors"][0]
    assert "repo_url" in output["errors"][1]


def test_interrupted_field_present_when_true() -> None:
    """The interrupted field is present when set to True."""
    output = assemble_output([], [], interrupted=True)
    assert output["interrupted"] is True


def test_interrupted_field_absent_when_false() -> None:
    """The interrupted field is absent when not interrupted."""
    output = assemble_output([], [])
    assert "interrupted" not in output
